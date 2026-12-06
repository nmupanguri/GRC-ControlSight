from datetime import datetime
from sqlalchemy import text
from grc_assurance.database import db


class ReportGenerator:
    """Generate audit reports and workpapers."""

    @staticmethod
    def generate_control_testing_summary():
        """Generate a summary of all control testing results."""
        try:
            query = text("""
                SELECT
                    control_id,
                    COUNT(*) as execution_count,
                    SUM(CASE WHEN test_status = 'PASS' THEN 1 ELSE 0 END) as pass_count,
                    SUM(CASE WHEN test_status = 'FAIL' THEN 1 ELSE 0 END) as fail_count,
                    SUM(CASE WHEN test_status = 'ERROR' THEN 1 ELSE 0 END) as error_count,
                    SUM(exceptions_found) as total_exceptions,
                    MAX(execution_timestamp) as latest_execution,
                    AVG(execution_duration_seconds) as avg_duration
                FROM grc_assurance.assurance_execution
                GROUP BY control_id
                ORDER BY control_id
            """)

            with db.assurance_engine.connect() as conn:
                result = conn.execute(query)
                return result.fetchall()

        except Exception as e:
            raise Exception(f"Failed to generate control testing summary: {str(e)}")

    @staticmethod
    def generate_exception_report(start_date=None, end_date=None):
        """
        Generate a detailed exception report.

        Args:
            start_date: Filter exceptions from this date
            end_date: Filter exceptions to this date

        Returns:
            List of exception records
        """
        try:
            query = text("""
                SELECT
                    e.exception_id,
                    e.control_id,
                    e.execution_id,
                    e.record_identifier,
                    e.exception_description,
                    e.severity,
                    e.detection_timestamp,
                    e.exception_status,
                    c.control_name,
                    c.control_objective
                FROM grc_assurance.exception e
                JOIN grc_assurance.control_catalog c ON e.control_id = c.control_id
                ORDER BY e.detection_timestamp DESC
            """)

            with db.assurance_engine.connect() as conn:
                result = conn.execute(query)
                return result.fetchall()

        except Exception as e:
            raise Exception(f"Failed to generate exception report: {str(e)}")

    @staticmethod
    def generate_control_workpaper(control_id):
        """
        Generate a detailed audit workpaper for a specific control.

        Args:
            control_id: Control to generate workpaper for

        Returns:
            Dict with workpaper details
        """
        try:
            # Get control definition
            control_query = text("""
                SELECT
                    control_id,
                    control_name,
                    control_objective,
                    risk_addressed,
                    control_description,
                    control_owner,
                    control_frequency,
                    test_procedure,
                    expected_result,
                    exception_criteria,
                    evidence_source
                FROM grc_assurance.control_catalog
                WHERE control_id = :control_id
            """)

            # Get latest execution
            execution_query = text("""
                SELECT
                    execution_id,
                    execution_timestamp,
                    records_tested,
                    exceptions_found,
                    test_status,
                    execution_duration_seconds,
                    evidence_reference
                FROM grc_assurance.assurance_execution
                WHERE control_id = :control_id
                ORDER BY execution_timestamp DESC
                LIMIT 1
            """)

            # Get exceptions from latest execution
            exceptions_query = text("""
                SELECT
                    exception_id,
                    record_identifier,
                    exception_description,
                    severity,
                    detection_timestamp,
                    exception_status
                FROM grc_assurance.exception
                WHERE control_id = :control_id
                ORDER BY detection_timestamp DESC
            """)

            with db.assurance_engine.connect() as conn:
                control = conn.execute(control_query, {'control_id': control_id}).fetchone()
                execution = conn.execute(execution_query, {'control_id': control_id}).fetchone()
                exceptions = conn.execute(exceptions_query, {'control_id': control_id}).fetchall()

            if not control:
                raise ValueError(f"Control {control_id} not found")

            return {
                'control': control,
                'execution': execution,
                'exceptions': exceptions
            }

        except Exception as e:
            raise Exception(f"Failed to generate control workpaper: {str(e)}")

    @staticmethod
    def format_workpaper_text(workpaper_data):
        """
        Format workpaper data as readable text.

        Args:
            workpaper_data: Dict from generate_control_workpaper()

        Returns:
            str: Formatted workpaper text
        """
        control = workpaper_data['control']
        execution = workpaper_data['execution']
        exceptions = workpaper_data['exceptions']

        text_output = f"""
CONTROL TESTING WORKPAPER
==================================================
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

CONTROL INFORMATION
==================
Control ID: {control[0]}
Control Name: {control[1]}
Objective: {control[2]}
Risk Addressed: {control[3]}
Description: {control[4]}
Control Owner: {control[5]}
Testing Frequency: {control[6]}

TEST PROCEDURE
==============
{control[7]}

EXPECTED RESULT
===============
{control[8]}

EXCEPTION CRITERIA
==================
{control[9]}

EVIDENCE SOURCE
===============
{control[10]}

TESTING EXECUTION
=================
"""
        if execution:
            text_output += f"""
Execution ID: {execution[0]}
Execution Date: {execution[1]}
Records Tested: {execution[2]}
Exceptions Found: {execution[3]}
Test Status: {execution[4]}
Execution Duration: {execution[5]} seconds
Evidence Reference: {execution[6]}

"""
        else:
            text_output += "\nNo executions found for this control.\n\n"

        text_output += f"""EXCEPTIONS IDENTIFIED: {len(exceptions)}
=========================
"""
        if exceptions:
            for exc in exceptions:
                text_output += f"""
Exception ID: {exc[0]}
Record: {exc[1]}
Description: {exc[2]}
Severity: {exc[3]}
Detected: {exc[4]}
Status: {exc[5]}
---
"""
        else:
            text_output += "\nNo exceptions found in latest execution.\n"

        text_output += """
CONCLUSION
==========
"""
        if execution:
            if execution[4] == 'PASS':
                text_output += f"Control PASSED. All {execution[2]} records tested; no exceptions identified.\n"
            else:
                text_output += f"Control FAILED. {len(exceptions)} exception(s) identified during testing of {execution[2]} records.\n"
        else:
            text_output += "Control has not been tested.\n"

        return text_output

    @staticmethod
    def export_to_csv(data, filename):
        """
        Export data to CSV format.

        Args:
            data: List of tuples or DataFrame
            filename: Output filename

        Returns:
            bytes: CSV content
        """
        import pandas as pd

        if isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            df = data

        return df.to_csv(index=False).encode('utf-8')
