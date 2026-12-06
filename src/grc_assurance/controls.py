from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Tuple
import pandas as pd
from sqlalchemy import text
from grc_assurance.database import db

class ControlException:
    """Represents a single exception found by a control test."""
    def __init__(self, control_id: str, record_identifier: str, description: str, severity: str = "MEDIUM"):
        self.control_id = control_id
        self.record_identifier = record_identifier
        self.description = description
        self.severity = severity


class Control(ABC):
    """Base class for all control tests."""

    def __init__(self, control_id: str, control_name: str, control_objective: str, severity: str = "HIGH"):
        self.control_id = control_id
        self.control_name = control_name
        self.control_objective = control_objective
        self.severity = severity
        self.execution_timestamp = None
        self.records_tested = 0
        self.exceptions = []
        self.test_status = "NOT_TESTED"
        self.execution_duration_seconds = 0.0

    @abstractmethod
    def execute(self) -> List[ControlException]:
        """Execute the control test and return list of exceptions."""
        pass

    def _record_execution(self, execution_id: int):
        """Record this execution in the database."""
        pass


class DataCompletenessControl(Control):
    """DATA-001: Identify rental transactions with missing customer references."""

    def __init__(self):
        super().__init__(
            control_id="DATA-001",
            control_name="Data Completeness",
            control_objective="Ensure every rental transaction has a valid customer reference",
            severity="HIGH"
        )

    def execute(self) -> List[ControlException]:
        """Execute completeness test using SQL."""
        start_time = datetime.now()
        exceptions = []

        try:
            with open('/home/kelvin/Documents/GRC-ControlSight/sql/controls/completeness_test.sql', 'r') as f:
                query = f.read()

            with db.sakila_engine.connect() as conn:
                result = conn.execute(text(query))
                rows = result.fetchall()

            self.records_tested = len(rows)
            self.test_status = "PASS" if len(rows) == 0 else "FAIL"

            for row in rows:
                rental_id, customer_id, rental_date, description = row
                exceptions.append(ControlException(
                    control_id=self.control_id,
                    record_identifier=f"rental_{rental_id}",
                    description=description,
                    severity=self.severity
                ))

            self.exceptions = exceptions
            self.execution_timestamp = datetime.utcnow()
            self.execution_duration_seconds = (datetime.now() - start_time).total_seconds()

        except Exception as e:
            self.test_status = "ERROR"
            self.exceptions = [ControlException(
                control_id=self.control_id,
                record_identifier="ERROR",
                description=f"Test execution error: {str(e)}",
                severity="CRITICAL"
            )]

        return self.exceptions


class DuplicateTransactionControl(Control):
    """DATA-002: Identify duplicate payment transactions."""

    def __init__(self):
        super().__init__(
            control_id="DATA-002",
            control_name="Duplicate Transaction Detection",
            control_objective="Identify potentially duplicate payment transactions",
            severity="MEDIUM"
        )

    def execute(self) -> List[ControlException]:
        """Execute duplicate detection using SQL."""
        start_time = datetime.now()
        exceptions = []

        try:
            with open('/home/kelvin/Documents/GRC-ControlSight/sql/controls/duplicate_test.sql', 'r') as f:
                query = f.read()

            with db.sakila_engine.connect() as conn:
                result = conn.execute(text(query))
                rows = result.fetchall()

            # Count unique duplicate groups (each group reported multiple times)
            unique_groups = set()
            for row in rows:
                payment_id, customer_id, amount, payment_date, occ_count, dup_ids, description = row
                group_key = (customer_id, amount, str(payment_date)[:10])
                unique_groups.add(group_key)

            self.records_tested = len(rows)
            self.test_status = "PASS" if len(unique_groups) == 0 else "FAIL"

            for group_key in unique_groups:
                customer_id, amount, date_str = group_key
                exceptions.append(ControlException(
                    control_id=self.control_id,
                    record_identifier=f"customer_{customer_id}_amt_{amount}_date_{date_str}",
                    description=f"Customer {customer_id}: Multiple identical payments of ${amount} on {date_str}",
                    severity=self.severity
                ))

            self.exceptions = exceptions
            self.execution_timestamp = datetime.utcnow()
            self.execution_duration_seconds = (datetime.now() - start_time).total_seconds()

        except Exception as e:
            self.test_status = "ERROR"
            self.exceptions = [ControlException(
                control_id=self.control_id,
                record_identifier="ERROR",
                description=f"Test execution error: {str(e)}",
                severity="CRITICAL"
            )]

        return self.exceptions


class PaymentReconciliationControl(Control):
    """DATA-003: Reconcile payment totals calculated in SQL vs Python."""

    def __init__(self):
        super().__init__(
            control_id="DATA-003",
            control_name="Payment Reconciliation",
            control_objective="Verify SQL and Python calculations of payment totals agree",
            severity="HIGH"
        )

    def execute(self) -> List[ControlException]:
        """Execute reconciliation test using SQL and Pandas."""
        start_time = datetime.now()
        exceptions = []

        try:
            with open('/home/kelvin/Documents/GRC-ControlSight/sql/controls/reconciliation_test.sql', 'r') as f:
                query = f.read()

            # Get SQL results
            with db.sakila_engine.connect() as conn:
                result = conn.execute(text(query))
                rows = result.fetchall()

            sql_df = pd.DataFrame(rows, columns=[
                'customer_id', 'payment_year', 'payment_month', 'reporting_period',
                'transaction_count', 'total_amount', 'first_payment_date', 'last_payment_date'
            ])

            # Get raw payment data for Python reconciliation
            with db.sakila_engine.connect() as conn:
                result = conn.execute(text("SELECT customer_id, payment_date, amount FROM payment ORDER BY customer_id, payment_date"))
                payment_rows = result.fetchall()

            payments_df = pd.DataFrame(payment_rows, columns=['customer_id', 'payment_date', 'amount'])
            payments_df['payment_date'] = pd.to_datetime(payments_df['payment_date'])
            payments_df['payment_year'] = payments_df['payment_date'].dt.year
            payments_df['payment_month'] = payments_df['payment_date'].dt.month

            # Calculate totals in Python
            python_df = payments_df.groupby(['customer_id', 'payment_year', 'payment_month']).agg(
                transaction_count=('amount', 'count'),
                total_amount=('amount', 'sum')
            ).reset_index()

            self.records_tested = len(sql_df)

            # Compare SQL vs Python results
            mismatches = []
            for idx, row in sql_df.iterrows():
                py_match = python_df[
                    (python_df['customer_id'] == row['customer_id']) &
                    (python_df['payment_year'] == row['payment_year']) &
                    (python_df['payment_month'] == row['payment_month'])
                ]

                if py_match.empty:
                    mismatches.append((row['customer_id'], row['payment_year'], row['payment_month'], 'SQL result missing in Python'))
                else:
                    py_row = py_match.iloc[0]
                    if (abs(row['transaction_count'] - py_row['transaction_count']) > 0 or
                        abs(float(row['total_amount']) - float(py_row['total_amount'])) > 0.01):
                        mismatches.append((
                            row['customer_id'], row['payment_year'], row['payment_month'],
                            f"SQL: count={row['transaction_count']}, total={row['total_amount']}; "
                            f"Python: count={py_row['transaction_count']}, total={py_row['total_amount']}"
                        ))

            self.test_status = "PASS" if len(mismatches) == 0 else "FAIL"

            for customer_id, year, month, reason in mismatches:
                exceptions.append(ControlException(
                    control_id=self.control_id,
                    record_identifier=f"customer_{customer_id}_{year}_{month:02d}",
                    description=f"Reconciliation mismatch for {customer_id}/{year}-{month:02d}: {reason}",
                    severity="HIGH"
                ))

            self.exceptions = exceptions
            self.execution_timestamp = datetime.utcnow()
            self.execution_duration_seconds = (datetime.now() - start_time).total_seconds()

        except Exception as e:
            self.test_status = "ERROR"
            self.exceptions = [ControlException(
                control_id=self.control_id,
                record_identifier="ERROR",
                description=f"Test execution error: {str(e)}",
                severity="CRITICAL"
            )]

        return self.exceptions


class AccessReviewControl(Control):
    """ACCESS-001: Identify users with access that doesn't match approved baseline."""

    def __init__(self):
        super().__init__(
            control_id="ACCESS-001",
            control_name="Access Review",
            control_objective="Verify assigned access matches approved baseline",
            severity="HIGH"
        )

    def execute(self) -> List[ControlException]:
        """Execute access review using synthetic data."""
        start_time = datetime.now()
        exceptions = []

        try:
            # MySQL-compatible query to find access mismatches
            query = """
            SELECT
                u.user_id,
                u.username,
                assigned_roles.role_id as assigned_role,
                approved_roles.role_id as approved_role,
                CASE
                    WHEN assigned_roles.role_id IS NOT NULL AND approved_roles.role_id IS NULL THEN 'Unauthorized Access'
                    WHEN assigned_roles.role_id IS NULL AND approved_roles.role_id IS NOT NULL THEN 'Missing Assigned Access'
                    WHEN assigned_roles.role_id IS NOT NULL AND approved_roles.role_id IS NOT NULL AND assigned_roles.role_id != approved_roles.role_id THEN 'Role Mismatch'
                END as access_issue
            FROM grc_assurance.synthetic_users u
            LEFT JOIN grc_assurance.synthetic_role_assignments assigned_roles ON u.user_id = assigned_roles.user_id
            LEFT JOIN grc_assurance.synthetic_approved_roles approved_roles ON u.user_id = approved_roles.user_id AND assigned_roles.role_id = approved_roles.role_id
            WHERE (assigned_roles.role_id IS NOT NULL AND approved_roles.role_id IS NULL)
               OR (assigned_roles.role_id IS NULL AND approved_roles.role_id IS NOT NULL)
            UNION ALL
            SELECT
                u.user_id,
                u.username,
                sra.role_id as assigned_role,
                sar.role_id as approved_role,
                'Role Mismatch' as access_issue
            FROM grc_assurance.synthetic_users u
            INNER JOIN grc_assurance.synthetic_role_assignments sra ON u.user_id = sra.user_id
            INNER JOIN grc_assurance.synthetic_approved_roles sar ON u.user_id = sar.user_id
            WHERE sra.role_id != sar.role_id
            """

            with db.assurance_engine.connect() as conn:
                result = conn.execute(text(query))
                rows = result.fetchall()

            self.records_tested = len(rows)
            self.test_status = "PASS" if len(rows) == 0 else "FAIL"

            for row in rows:
                user_id, username, assigned_role, approved_role, issue = row
                exceptions.append(ControlException(
                    control_id=self.control_id,
                    record_identifier=f"user_{user_id}_{username}_role_{assigned_role or approved_role}",
                    description=f"User {username}: {issue}",
                    severity=self.severity
                ))

            self.exceptions = exceptions
            self.execution_timestamp = datetime.utcnow()
            self.execution_duration_seconds = (datetime.now() - start_time).total_seconds()

        except Exception as e:
            self.test_status = "ERROR"
            self.exceptions = [ControlException(
                control_id=self.control_id,
                record_identifier="ERROR",
                description=f"Test execution error: {str(e)}",
                severity="CRITICAL"
            )]

        return self.exceptions
