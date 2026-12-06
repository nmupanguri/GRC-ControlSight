from datetime import datetime
from typing import List
from sqlalchemy import text
from grc_assurance.database import db
from grc_assurance.controls import Control, ControlException


class ExecutionRecord:
    """Represents a control execution record."""
    def __init__(self, execution_id: int, control_id: str, records_tested: int,
                 exceptions_found: int, test_status: str, duration: float):
        self.execution_id = execution_id
        self.control_id = control_id
        self.records_tested = records_tested
        self.exceptions_found = exceptions_found
        self.test_status = test_status
        self.duration = duration


class EvidenceCollector:
    """Collects and persists control execution evidence."""

    @staticmethod
    def record_control_execution(control: Control, evidence_reference: str = None) -> ExecutionRecord:
        """
        Record a control execution in the database.
        Returns the execution ID for linking exceptions.
        """
        try:
            query = text("""
                INSERT INTO grc_assurance.assurance_execution
                (control_id, execution_timestamp, records_tested, exceptions_found, test_status, execution_duration_seconds, evidence_reference)
                VALUES (:control_id, :execution_ts, :records_tested, :exceptions_found, :test_status, :duration, :evidence_ref)
            """)

            with db.assurance_engine.connect() as conn:
                result = conn.execute(query, {
                    'control_id': control.control_id,
                    'execution_ts': control.execution_timestamp or datetime.utcnow(),
                    'records_tested': control.records_tested,
                    'exceptions_found': len(control.exceptions),
                    'test_status': control.test_status,
                    'duration': control.execution_duration_seconds,
                    'evidence_ref': evidence_reference or f"{control.control_id}_exec_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                })
                conn.commit()

                # Get the inserted execution ID
                select_query = text("""
                    SELECT MAX(execution_id) as execution_id
                    FROM grc_assurance.assurance_execution
                    WHERE control_id = :control_id
                """)
                result = conn.execute(select_query, {'control_id': control.control_id})
                execution_id = result.fetchone()[0]

            return ExecutionRecord(
                execution_id=execution_id,
                control_id=control.control_id,
                records_tested=control.records_tested,
                exceptions_found=len(control.exceptions),
                test_status=control.test_status,
                duration=control.execution_duration_seconds
            )

        except Exception as e:
            raise Exception(f"Failed to record control execution: {str(e)}")

    @staticmethod
    def record_exceptions(execution_record: ExecutionRecord, exceptions: List[ControlException]):
        """
        Record exceptions found during a control execution.
        Prevents duplicate exceptions across multiple runs.
        """
        if not exceptions:
            return

        try:
            for exception in exceptions:
                # Check if this exception already exists for this control
                check_query = text("""
                    SELECT exception_id FROM grc_assurance.exception
                    WHERE control_id = :control_id
                      AND record_identifier = :record_id
                      AND exception_status = 'OPEN'
                    LIMIT 1
                """)

                with db.assurance_engine.connect() as conn:
                    result = conn.execute(check_query, {
                        'control_id': exception.control_id,
                        'record_id': exception.record_identifier
                    })
                    existing = result.fetchone()

                    if existing:
                        # Exception already recorded, update execution link
                        continue
                    else:
                        # Insert new exception
                        insert_query = text("""
                            INSERT INTO grc_assurance.exception
                            (control_id, execution_id, record_identifier, exception_description, severity, detection_timestamp, exception_status)
                            VALUES (:control_id, :execution_id, :record_id, :description, :severity, :detection_ts, 'OPEN')
                        """)

                        conn.execute(insert_query, {
                            'control_id': exception.control_id,
                            'execution_id': execution_record.execution_id,
                            'record_id': exception.record_identifier,
                            'description': exception.description,
                            'severity': exception.severity,
                            'detection_ts': datetime.utcnow()
                        })
                        conn.commit()

        except Exception as e:
            raise Exception(f"Failed to record exceptions: {str(e)}")

    @staticmethod
    def get_execution_history(control_id: str, limit: int = 10):
        """Retrieve execution history for a control."""
        try:
            query = text("""
                SELECT
                    execution_id,
                    control_id,
                    execution_timestamp,
                    records_tested,
                    exceptions_found,
                    test_status,
                    execution_duration_seconds,
                    evidence_reference
                FROM grc_assurance.assurance_execution
                WHERE control_id = :control_id
                ORDER BY execution_timestamp DESC
                LIMIT :limit
            """)

            with db.assurance_engine.connect() as conn:
                result = conn.execute(query, {'control_id': control_id, 'limit': limit})
                return result.fetchall()

        except Exception as e:
            raise Exception(f"Failed to retrieve execution history: {str(e)}")

    @staticmethod
    def get_control_summary():
        """Get summary statistics for all controls."""
        try:
            query = text("""
                SELECT
                    COUNT(DISTINCT control_id) as total_controls,
                    COUNT(DISTINCT CASE WHEN test_status = 'PASS' THEN control_id END) as controls_passed,
                    COUNT(DISTINCT CASE WHEN test_status = 'FAIL' THEN control_id END) as controls_failed,
                    COUNT(DISTINCT CASE WHEN test_status = 'ERROR' THEN control_id END) as controls_error,
                    COUNT(*) as total_executions,
                    SUM(exceptions_found) as total_exceptions,
                    MAX(execution_timestamp) as latest_execution
                FROM grc_assurance.assurance_execution
            """)

            with db.assurance_engine.connect() as conn:
                result = conn.execute(query)
                return result.fetchone()

        except Exception as e:
            raise Exception(f"Failed to get control summary: {str(e)}")
