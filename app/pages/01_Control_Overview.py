import streamlit as st
import pandas as pd
import sys
import os
from sqlalchemy import text

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from grc_assurance.database import db
from grc_assurance.evidence import EvidenceCollector
from components.tables import display_control_catalog_table, display_execution_history_table
from components.metrics import format_timestamp, display_status_badge

st.set_page_config(page_title="Control Overview", page_icon="📋", layout="wide")

# Initialize database
if 'db_connected' not in st.session_state:
    try:
        db.connect()
        st.session_state.db_connected = True
    except Exception as e:
        st.error(f"Database connection failed: {str(e)}")
        st.session_state.db_connected = False

st.title("📋 Control Overview")

if not st.session_state.db_connected:
    st.error("Database not connected")
    st.stop()

# Control Catalog
st.markdown("## Control Catalog")

try:
    query = text("""
        SELECT
            control_id,
            control_name,
            control_objective,
            risk_addressed,
            control_owner,
            control_frequency
        FROM grc_assurance.control_catalog
        ORDER BY control_id
    """)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(query)
        catalog_data = result.fetchall()

    if catalog_data:
        display_control_catalog_table(catalog_data)
    else:
        st.info("No controls found in catalog")

except Exception as e:
    st.error(f"Failed to load control catalog: {str(e)}")

# Control Status Summary
st.markdown("## Control Test Status")

try:
    # Get latest execution for each control
    status_query = text("""
        SELECT
            ae.control_id,
            cc.control_name,
            ae.test_status,
            ae.execution_timestamp,
            ae.records_tested,
            ae.exceptions_found,
            ae.execution_duration_seconds
        FROM grc_assurance.assurance_execution ae
        JOIN grc_assurance.control_catalog cc ON ae.control_id = cc.control_id
        WHERE ae.execution_id IN (
            SELECT MAX(execution_id)
            FROM grc_assurance.assurance_execution
            GROUP BY control_id
        )
        ORDER BY ae.control_id
    """)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(status_query)
        status_data = result.fetchall()

    if status_data:
        df = pd.DataFrame(status_data, columns=[
            'Control ID', 'Control Name', 'Status', 'Last Executed',
            'Records Tested', 'Exceptions', 'Duration (sec)'
        ])

        # Format date column
        df['Last Executed'] = df['Last Executed'].apply(format_timestamp)

        st.dataframe(df, use_container_width=True, hide_index=True)

        # Summary by status
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            pass_count = len(df[df['Status'] == 'PASS'])
            st.metric("Passed", pass_count, delta=None)
        with col2:
            fail_count = len(df[df['Status'] == 'FAIL'])
            st.metric("Failed", fail_count, delta=None)
        with col3:
            error_count = len(df[df['Status'] == 'ERROR'])
            st.metric("Errors", error_count, delta=None)
        with col4:
            not_tested = len(df[df['Status'] == 'NOT_TESTED'])
            st.metric("Not Tested", not_tested, delta=None)
    else:
        st.info("No test executions found. Run tests from Control Testing page.")

except Exception as e:
    st.error(f"Failed to load control status: {str(e)}")

# Selected Control Details
st.markdown("## Control Details")

if status_data:
    control_ids = [row[0] for row in status_data]
    selected_control = st.selectbox("Select a control to view details", control_ids)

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

        with db.assurance_engine.connect() as conn:
            result = conn.execute(control_query, {'control_id': selected_control})
            control_detail = result.fetchone()

        if control_detail:
            col1, col2 = st.columns([1, 1])

            with col1:
                st.markdown("### Control Information")
                st.markdown(f"**Name:** {control_detail[1]}")
                st.markdown(f"**Objective:** {control_detail[2]}")
                st.markdown(f"**Risk Addressed:** {control_detail[3]}")
                st.markdown(f"**Owner:** {control_detail[5]}")
                st.markdown(f"**Frequency:** {control_detail[6]}")

            with col2:
                st.markdown("### Testing Details")
                st.markdown(f"**Test Procedure:** {control_detail[7]}")
                st.markdown(f"**Expected Result:** {control_detail[8]}")
                st.markdown(f"**Exception Criteria:** {control_detail[9]}")
                st.markdown(f"**Evidence Source:** {control_detail[10]}")

            st.markdown("### Description")
            st.markdown(control_detail[4])

        # Execution history for this control
        st.markdown("### Execution History")
        exec_query = text("""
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
            LIMIT 10
        """)

        with db.assurance_engine.connect() as conn:
            result = conn.execute(exec_query, {'control_id': selected_control})
            exec_data = result.fetchall()

        if exec_data:
            display_execution_history_table(exec_data)
        else:
            st.info("No execution history for this control")

    except Exception as e:
        st.error(f"Failed to load control details: {str(e)}")
