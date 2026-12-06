import streamlit as st
import pandas as pd
from sqlalchemy import text
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from grc_assurance.database import db
from components.tables import create_exception_filter_form, build_exception_filter_query
from components.metrics import format_timestamp, display_severity_badge

st.set_page_config(page_title="Exception Management", page_icon="⚠️", layout="wide")

# Initialize database
if 'db_connected' not in st.session_state:
    try:
        db.connect()
        st.session_state.db_connected = True
    except Exception as e:
        st.error(f"Database connection failed: {str(e)}")
        st.session_state.db_connected = False

st.title("⚠️ Exception Management")

if not st.session_state.db_connected:
    st.error("Database not connected")
    st.stop()

# Exception Filters
filters = create_exception_filter_form()

# Build filter query
filter_where = build_exception_filter_query(filters)

try:
    # Base query
    base_query = """
        SELECT
            e.exception_id,
            e.control_id,
            e.execution_id,
            e.record_identifier,
            e.exception_description,
            e.severity,
            e.detection_timestamp,
            e.exception_status
        FROM grc_assurance.exception e
        WHERE 1=1
    """

    if filter_where:
        base_query += f" AND {filter_where}"

    base_query += " ORDER BY e.detection_timestamp DESC"

    query = text(base_query)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(query)
        exception_data = result.fetchall()

    # Display metrics
    st.markdown("## Exception Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Exceptions", len(exception_data))

    with col2:
        open_count = len([e for e in exception_data if e[7] == 'OPEN'])
        st.metric("Open", open_count)

    with col3:
        closed_count = len([e for e in exception_data if e[7] == 'CLOSED'])
        st.metric("Closed", closed_count)

    with col4:
        ack_count = len([e for e in exception_data if e[7] == 'ACKNOWLEDGED'])
        st.metric("Acknowledged", ack_count)

    # Exception table
    st.markdown("## Exception Details")

    if exception_data:
        # Create DataFrame
        df = pd.DataFrame(exception_data, columns=[
            'Exception ID', 'Control ID', 'Execution ID', 'Record ID',
            'Description', 'Severity', 'Detection Date', 'Status'
        ])

        df['Detection Date'] = df['Detection Date'].apply(format_timestamp)

        st.dataframe(
            df,
            use_container_width=True,
            height=400,
            hide_index=True,
            column_config={
                'Exception ID': st.column_config.NumberColumn(width='small'),
                'Control ID': st.column_config.TextColumn(width='small'),
                'Execution ID': st.column_config.NumberColumn(width='small'),
                'Record ID': st.column_config.TextColumn(width='medium'),
                'Description': st.column_config.TextColumn(width='large'),
                'Severity': st.column_config.TextColumn(width='small'),
                'Detection Date': st.column_config.TextColumn(width='medium'),
                'Status': st.column_config.TextColumn(width='small'),
            }
        )

        # Exception breakdown
        st.markdown("### Exception Breakdown")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### By Control")
            control_summary = df.groupby('Control ID').size().reset_index(name='Count')
            st.dataframe(control_summary, use_container_width=True, hide_index=True)

        with col2:
            st.markdown("#### By Severity")
            severity_order = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
            severity_summary = df['Severity'].value_counts().reindex(severity_order, fill_value=0)
            st.dataframe(
                pd.DataFrame({'Severity': severity_summary.index, 'Count': severity_summary.values}),
                use_container_width=True,
                hide_index=True
            )

        # CSV Export
        st.markdown("### Export")

        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Exceptions as CSV",
            data=csv,
            file_name="exceptions.csv",
            mime="text/csv"
        )

        # Exception Details
        st.markdown("### Exception Details")

        selected_exc_id = st.number_input(
            "Enter Exception ID to view details",
            min_value=0,
            value=0,
            step=1
        )

        if selected_exc_id > 0:
            detail_query = text("""
                SELECT
                    e.exception_id,
                    e.control_id,
                    e.execution_id,
                    e.record_identifier,
                    e.exception_description,
                    e.severity,
                    e.detection_timestamp,
                    e.exception_status,
                    cc.control_name,
                    cc.control_objective
                FROM grc_assurance.exception e
                JOIN grc_assurance.control_catalog cc ON e.control_id = cc.control_id
                WHERE e.exception_id = :exc_id
            """)

            with db.assurance_engine.connect() as conn:
                result = conn.execute(detail_query, {'exc_id': selected_exc_id})
                detail = result.fetchone()

            if detail:
                col1, col2 = st.columns([1, 1])

                with col1:
                    st.markdown("### Exception Details")
                    st.markdown(f"**ID:** {detail[0]}")
                    st.markdown(f"**Control:** {detail[1]} - {detail[8]}")
                    st.markdown(f"**Record:** {detail[3]}")
                    st.markdown(f"**Severity:** {detail[5]}")
                    st.markdown(f"**Status:** {detail[7]}")
                    st.markdown(f"**Detected:** {format_timestamp(detail[6])}")

                with col2:
                    st.markdown("### Control Objective")
                    st.markdown(detail[9])

                st.markdown("### Description")
                st.markdown(detail[4])

                # Update exception status
                st.markdown("### Update Status")
                new_status = st.selectbox(
                    "Change exception status",
                    ['OPEN', 'ACKNOWLEDGED', 'CLOSED'],
                    index=0 if detail[7] == 'OPEN' else (1 if detail[7] == 'ACKNOWLEDGED' else 2)
                )

                if st.button("Update Status"):
                    update_query = text("""
                        UPDATE grc_assurance.exception
                        SET exception_status = :status
                        WHERE exception_id = :exc_id
                    """)

                    with db.assurance_engine.connect() as conn:
                        conn.execute(update_query, {'status': new_status, 'exc_id': selected_exc_id})
                        conn.commit()

                    st.success(f"✅ Exception {selected_exc_id} status updated to {new_status}")

            else:
                st.warning(f"Exception {selected_exc_id} not found")

    else:
        st.info("No exceptions found matching filter criteria")

except Exception as e:
    st.error(f"Failed to load exceptions: {str(e)}")
