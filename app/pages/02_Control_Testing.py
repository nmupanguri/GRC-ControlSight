import streamlit as st
import time
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from grc_assurance.database import db
from grc_assurance.controls import (
    DataCompletenessControl,
    DuplicateTransactionControl,
    PaymentReconciliationControl,
    AccessReviewControl
)
from grc_assurance.evidence import EvidenceCollector
from components.metrics import display_status_badge, display_severity_badge

st.set_page_config(page_title="Control Testing", page_icon="🧪", layout="wide")

# Initialize database
if 'db_connected' not in st.session_state:
    try:
        db.connect()
        st.session_state.db_connected = True
    except Exception as e:
        st.error(f"Database connection failed: {str(e)}")
        st.session_state.db_connected = False

st.title("🧪 Control Testing")

if not st.session_state.db_connected:
    st.error("Database not connected")
    st.stop()

# Control definitions
CONTROLS = {
    'DATA-001': DataCompletenessControl(),
    'DATA-002': DuplicateTransactionControl(),
    'DATA-003': PaymentReconciliationControl(),
    'ACCESS-001': AccessReviewControl()
}

# Run All Tests Button
st.markdown("## Execute Controls")

col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    st.markdown("Click 'Run All Tests' to execute all control tests and persist results.")

with col2:
    if st.button("▶️ Run All Tests", key='run_all_tests'):
        st.session_state.run_tests = True

with col3:
    st.markdown("")

# Execute tests if requested
if 'run_tests' in st.session_state and st.session_state.run_tests:
    progress_bar = st.progress(0)
    status_text = st.empty()

    results = {}
    total_controls = len(CONTROLS)

    for idx, (control_id, control) in enumerate(CONTROLS.items()):
        status_text.markdown(f"**Executing {control_id}...**")

        try:
            # Execute control
            exceptions = control.execute()

            # Record execution
            execution = EvidenceCollector.record_control_execution(control)
            EvidenceCollector.record_exceptions(execution, exceptions)

            results[control_id] = {
                'status': control.test_status,
                'records_tested': control.records_tested,
                'exceptions_found': len(exceptions),
                'duration': control.execution_duration_seconds,
                'exceptions': exceptions,
                'execution_id': execution.execution_id
            }

            status_text.markdown(f"✅ {control_id} completed")

        except Exception as e:
            results[control_id] = {
                'status': 'ERROR',
                'error': str(e),
                'records_tested': 0,
                'exceptions_found': 0,
                'duration': 0
            }
            status_text.markdown(f"❌ {control_id} failed: {str(e)}")

        progress_bar.progress((idx + 1) / total_controls)
        time.sleep(0.5)

    status_text.markdown("✅ **All tests completed!**")

    # Display results
    st.markdown("## Test Results")

    for control_id, result in results.items():
        with st.expander(f"{control_id}: {result['status']}", expanded=(result['status'] != 'PASS')):
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown(f"**Status:** {result['status']}")

            with col2:
                st.markdown(f"**Records Tested:** {result['records_tested']}")

            with col3:
                st.markdown(f"**Exceptions:** {result['exceptions_found']}")

            with col4:
                st.markdown(f"**Duration:** {result['duration']:.2f}s")

            # Exceptions details
            if result['exceptions_found'] > 0 and 'exceptions' in result:
                st.markdown("### Exceptions Identified")

                exc_list = []
                for exc in result['exceptions']:
                    exc_list.append({
                        'Record ID': exc.record_identifier,
                        'Description': exc.description,
                        'Severity': exc.severity
                    })

                # Show first 5, with option to expand
                for i, exc in enumerate(exc_list[:5]):
                    col1, col2, col3 = st.columns([0.3, 1, 0.5])
                    with col1:
                        display_severity_badge(exc['Severity'])
                    with col2:
                        st.caption(f"**{exc['Record ID']}:** {exc['Description'][:100]}")

                if len(exc_list) > 5:
                    st.caption(f"... and {len(exc_list) - 5} more exceptions")

            elif 'error' in result:
                st.error(result['error'])

    # Summary
    st.markdown("## Execution Summary")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        passed = len([r for r in results.values() if r['status'] == 'PASS'])
        st.metric("Passed", passed)

    with col2:
        failed = len([r for r in results.values() if r['status'] == 'FAIL'])
        st.metric("Failed", failed)

    with col3:
        errors = len([r for r in results.values() if r['status'] == 'ERROR'])
        st.metric("Errors", errors)

    with col4:
        total_exceptions = sum([r['exceptions_found'] for r in results.values()])
        st.metric("Total Exceptions", total_exceptions)

    st.session_state.run_tests = False

else:
    # Show latest results
    st.markdown("## Latest Test Results")

    try:
        from sqlalchemy import text

        query = text("""
            SELECT
                ae.control_id,
                ae.test_status,
                ae.execution_timestamp,
                ae.records_tested,
                ae.exceptions_found,
                ae.execution_duration_seconds
            FROM grc_assurance.assurance_execution ae
            WHERE ae.execution_id IN (
                SELECT MAX(execution_id)
                FROM grc_assurance.assurance_execution
                GROUP BY control_id
            )
            ORDER BY ae.control_id
        """)

        with db.assurance_engine.connect() as conn:
            result = conn.execute(query)
            latest_results = result.fetchall()

        if latest_results:
            for row in latest_results:
                control_id, status, timestamp, records, exceptions, duration = row

                with st.expander(f"{control_id}: {status} - {timestamp}"):
                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.markdown(f"**Status:** {status}")
                    with col2:
                        st.markdown(f"**Records:** {records}")
                    with col3:
                        st.markdown(f"**Exceptions:** {exceptions}")
                    with col4:
                        st.markdown(f"**Duration:** {duration:.2f}s")

                    # Show exceptions for this control
                    if exceptions > 0:
                        exc_query = text("""
                            SELECT
                                record_identifier,
                                exception_description,
                                severity
                            FROM grc_assurance.exception
                            WHERE control_id = :control_id
                            AND exception_status = 'OPEN'
                            LIMIT 10
                        """)

                        with db.assurance_engine.connect() as conn:
                            exc_result = conn.execute(exc_query, {'control_id': control_id})
                            exceptions_data = exc_result.fetchall()

                        for exc in exceptions_data:
                            col1, col2 = st.columns([0.2, 1])
                            with col1:
                                display_severity_badge(exc[2])
                            with col2:
                                st.caption(f"**{exc[0]}:** {exc[1][:80]}")

        else:
            st.info("No test results available. Run tests to see results.")

    except Exception as e:
        st.warning(f"Could not load latest results: {str(e)}")

# Manual control selection
st.markdown("---")
st.markdown("## Run Individual Control")

selected_control = st.selectbox("Select a control to run", list(CONTROLS.keys()))

if st.button(f"▶️ Run {selected_control}"):
    with st.spinner(f"Running {selected_control}..."):
        try:
            control = CONTROLS[selected_control]
            exceptions = control.execute()

            # Record execution
            execution = EvidenceCollector.record_control_execution(control)
            EvidenceCollector.record_exceptions(execution, exceptions)

            # Display result
            st.success(f"✅ {selected_control} completed")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Status", control.test_status)
            with col2:
                st.metric("Records Tested", control.records_tested)
            with col3:
                st.metric("Exceptions", len(exceptions))
            with col4:
                st.metric("Duration", f"{control.execution_duration_seconds:.2f}s")

            if exceptions:
                st.markdown("### Exceptions")
                for exc in exceptions[:10]:
                    col1, col2 = st.columns([0.2, 1])
                    with col1:
                        display_severity_badge(exc.severity)
                    with col2:
                        st.caption(f"**{exc.record_identifier}:** {exc.description[:100]}")

        except Exception as e:
            st.error(f"Failed to run control: {str(e)}")
