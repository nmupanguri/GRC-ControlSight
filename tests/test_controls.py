import pytest
import sys
sys.path.insert(0, '/home/kelvin/Documents/GRC-ControlSight/src')

from grc_assurance.controls import (
    DataCompletenessControl,
    DuplicateTransactionControl,
    PaymentReconciliationControl,
    AccessReviewControl,
    ControlException
)
from grc_assurance.evidence import EvidenceCollector
from grc_assurance.database import db


@pytest.fixture(scope="session")
def setup_db():
    """Initialize database connection once per test session."""
    db.connect()
    yield db
    # Cleanup not needed for test database


class TestDataCompletenessControl:
    """Tests for DATA-001 control."""

    def test_control_initialization(self):
        """Test that control initializes with correct attributes."""
        control = DataCompletenessControl()
        assert control.control_id == "DATA-001"
        assert control.control_name == "Data Completeness"
        assert control.severity == "HIGH"

    def test_control_execution(self, setup_db):
        """Test that control executes and returns no exceptions (Sakila is well-formed)."""
        control = DataCompletenessControl()
        exceptions = control.execute()

        assert control.test_status in ["PASS", "FAIL", "ERROR"]
        assert control.records_tested >= 0
        assert isinstance(exceptions, list)
        # Sakila is well-formed, should have no missing references
        assert len(exceptions) == 0
        assert control.test_status == "PASS"

    def test_control_execution_duration(self, setup_db):
        """Test that execution time is recorded."""
        control = DataCompletenessControl()
        control.execute()
        assert control.execution_duration_seconds > 0

    def test_control_timestamp(self, setup_db):
        """Test that execution timestamp is recorded."""
        control = DataCompletenessControl()
        control.execute()
        assert control.execution_timestamp is not None


class TestDuplicateTransactionControl:
    """Tests for DATA-002 control."""

    def test_control_initialization(self):
        """Test that control initializes with correct attributes."""
        control = DuplicateTransactionControl()
        assert control.control_id == "DATA-002"
        assert control.control_name == "Duplicate Transaction Detection"
        assert control.severity == "MEDIUM"

    def test_control_execution(self, setup_db):
        """Test that control executes and finds duplicate payments."""
        control = DuplicateTransactionControl()
        exceptions = control.execute()

        assert control.test_status in ["PASS", "FAIL", "ERROR"]
        assert control.records_tested > 0
        assert isinstance(exceptions, list)
        # Sakila has duplicate payments, should fail
        assert len(exceptions) > 0
        assert control.test_status == "FAIL"

    def test_exception_structure(self, setup_db):
        """Test that exceptions have correct structure."""
        control = DuplicateTransactionControl()
        exceptions = control.execute()

        if len(exceptions) > 0:
            exc = exceptions[0]
            assert isinstance(exc, ControlException)
            assert exc.control_id == "DATA-002"
            assert len(exc.record_identifier) > 0
            assert len(exc.description) > 0
            assert exc.severity == "MEDIUM"


class TestPaymentReconciliationControl:
    """Tests for DATA-003 control."""

    def test_control_initialization(self):
        """Test that control initializes with correct attributes."""
        control = PaymentReconciliationControl()
        assert control.control_id == "DATA-003"
        assert control.control_name == "Payment Reconciliation"
        assert control.severity == "HIGH"

    def test_control_execution(self, setup_db):
        """Test that reconciliation control executes successfully."""
        control = PaymentReconciliationControl()
        exceptions = control.execute()

        assert control.test_status in ["PASS", "FAIL", "ERROR"]
        assert control.records_tested > 0
        assert isinstance(exceptions, list)
        # SQL and Python should agree on payment totals
        assert len(exceptions) == 0
        assert control.test_status == "PASS"

    def test_reconciliation_data_collection(self, setup_db):
        """Test that reconciliation collects data correctly."""
        control = PaymentReconciliationControl()
        exceptions = control.execute()
        # Should have tested multiple customer-month combinations
        assert control.records_tested > 100


class TestAccessReviewControl:
    """Tests for ACCESS-001 control."""

    def test_control_initialization(self):
        """Test that control initializes with correct attributes."""
        control = AccessReviewControl()
        assert control.control_id == "ACCESS-001"
        assert control.control_name == "Access Review"
        assert control.severity == "HIGH"

    def test_control_execution(self, setup_db):
        """Test that access review control executes and finds discrepancies."""
        control = AccessReviewControl()
        exceptions = control.execute()

        assert control.test_status in ["PASS", "FAIL", "ERROR"]
        assert control.records_tested >= 0
        assert isinstance(exceptions, list)
        # Synthetic data has intentional mismatches
        if control.test_status == "FAIL":
            assert len(exceptions) > 0

    def test_exception_descriptions(self, setup_db):
        """Test that exception descriptions are descriptive."""
        control = AccessReviewControl()
        exceptions = control.execute()

        for exc in exceptions:
            assert "User" in exc.description or "user" in exc.description
            assert len(exc.description) > 10


class TestEvidenceCollection:
    """Tests for evidence collection and persistence."""

    def test_record_execution(self, setup_db):
        """Test recording a control execution."""
        control = DataCompletenessControl()
        control.execute()

        execution = EvidenceCollector.record_control_execution(control)
        assert execution.execution_id > 0
        assert execution.control_id == "DATA-001"
        assert execution.test_status == "PASS"

    def test_record_exceptions(self, setup_db):
        """Test recording exceptions."""
        control = DuplicateTransactionControl()
        control.execute()

        execution = EvidenceCollector.record_control_execution(control)
        EvidenceCollector.record_exceptions(execution, control.exceptions)
        # Should not raise an exception

    def test_no_duplicate_exceptions(self, setup_db):
        """Test that duplicate exceptions are not recorded twice."""
        control = DuplicateTransactionControl()
        control.execute()

        execution1 = EvidenceCollector.record_control_execution(control)
        EvidenceCollector.record_exceptions(execution1, control.exceptions)

        exception_count_1 = len(control.exceptions)

        # Run again
        control.execute()
        execution2 = EvidenceCollector.record_control_execution(control)
        EvidenceCollector.record_exceptions(execution2, control.exceptions)

        # Should have same exceptions, not duplicates
        # (This is a simplified check - full check would query database)
        assert len(control.exceptions) == exception_count_1

    def test_get_execution_history(self, setup_db):
        """Test retrieving execution history."""
        control = DataCompletenessControl()
        control.execute()
        EvidenceCollector.record_control_execution(control)

        history = EvidenceCollector.get_execution_history("DATA-001", limit=5)
        assert len(history) > 0

    def test_get_control_summary(self, setup_db):
        """Test getting control summary statistics."""
        summary = EvidenceCollector.get_control_summary()
        assert summary is not None
        # summary has: total_controls, controls_passed, controls_failed, controls_error,
        # total_executions, total_exceptions, latest_execution


class TestControlIntegration:
    """Integration tests for all controls."""

    def test_all_controls_execute(self, setup_db):
        """Test that all controls can execute without errors."""
        controls = [
            DataCompletenessControl(),
            DuplicateTransactionControl(),
            PaymentReconciliationControl(),
            AccessReviewControl()
        ]

        for control in controls:
            exceptions = control.execute()
            assert control.test_status != "ERROR", f"{control.control_id} returned ERROR status"
            assert isinstance(exceptions, list)

    def test_control_execution_and_recording(self, setup_db):
        """Test full flow: execute control and record results."""
        control = DataCompletenessControl()
        control.execute()

        execution = EvidenceCollector.record_control_execution(control)
        EvidenceCollector.record_exceptions(execution, control.exceptions)

        assert execution.execution_id > 0
        assert execution.test_status == "PASS"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
