import streamlit as st
import pandas as pd
from sqlalchemy import text
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from grc_assurance.database import db
from grc_assurance.reporting import ReportGenerator
from components.metrics import format_timestamp

st.set_page_config(page_title="Evidence Explorer", page_icon="📄", layout="wide")

# Initialize database
if 'db_connected' not in st.session_state:
    try:
        db.connect()
        st.session_state.db_connected = True
    except Exception as e:
        st.error(f"Database connection failed: {str(e)}")
        st.session_state.db_connected = False

st.title("📄 Evidence Explorer")

if not st.session_state.db_connected:
    st.error("Database not connected")
    st.stop()

# Tab selection
tab1, tab2, tab3 = st.tabs(["Execution History", "Control Workpapers", "Reports"])

# Tab 1: Execution History
with tab1:
    st.markdown("## Execution History")

    try:
        # Filter options
        col1, col2, col3 = st.columns(3)

        with col1:
            control_filter = st.multiselect(
                "Filter by Control",
                options=['DATA-001', 'DATA-002', 'DATA-003', 'ACCESS-001']
            )

        with col2:
            status_filter = st.multiselect(
                "Filter by Status",
                options=['PASS', 'FAIL', 'ERROR', 'NOT_TESTED']
            )

        with col3:
            limit = st.slider("Show last N executions", 5, 100, 20)

        # Build query
        query = "SELECT * FROM grc_assurance.assurance_execution WHERE 1=1"
        params = {}

        if control_filter:
            controls_str = "', '".join(control_filter)
            query += f" AND control_id IN ('{controls_str}')"

        if status_filter:
            status_str = "', '".join(status_filter)
            query += f" AND test_status IN ('{status_str}')"

        query += f" ORDER BY execution_timestamp DESC LIMIT {limit}"

        with db.assurance_engine.connect() as conn:
            result = conn.execute(text(query))
            execution_data = result.fetchall()

        if execution_data:
            df = pd.DataFrame(execution_data, columns=[
                'Execution ID', 'Control ID', 'Timestamp', 'Records Tested',
                'Exceptions Found', 'Status', 'Duration (sec)', 'Evidence Ref', 'Created'
            ])

            # Format timestamp columns
            df['Timestamp'] = df['Timestamp'].apply(format_timestamp)
            df['Created'] = df['Created'].apply(format_timestamp)

            st.dataframe(
                df[['Execution ID', 'Control ID', 'Timestamp', 'Records Tested', 'Exceptions Found', 'Status', 'Duration (sec)']],
                use_container_width=True,
                height=400,
                hide_index=True
            )

            # CSV export
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Execution History as CSV",
                data=csv,
                file_name="execution_history.csv",
                mime="text/csv"
            )

        else:
            st.info("No execution history found matching filter criteria")

    except Exception as e:
        st.error(f"Failed to load execution history: {str(e)}")

# Tab 2: Control Workpapers
with tab2:
    st.markdown("## Control Testing Workpapers")

    control_id = st.selectbox(
        "Select a control to view workpaper",
        options=['DATA-001', 'DATA-002', 'DATA-003', 'ACCESS-001']
    )

    if st.button("Generate Workpaper"):
        try:
            workpaper_data = ReportGenerator.generate_control_workpaper(control_id)
            workpaper_text = ReportGenerator.format_workpaper_text(workpaper_data)

            # Display workpaper
            st.markdown(workpaper_text)

            # Export options
            col1, col2 = st.columns(2)

            with col1:
                st.download_button(
                    label="📥 Download Workpaper as TXT",
                    data=workpaper_text.encode('utf-8'),
                    file_name=f"workpaper_{control_id}.txt",
                    mime="text/plain"
                )

            with col2:
                # Create CSV version
                control_data = workpaper_data['control']
                execution_data = workpaper_data['execution']
                exceptions_data = workpaper_data['exceptions']

                if execution_data:
                    csv_data = f"""Control ID,{control_data[0]}
Control Name,{control_data[1]}
Execution ID,{execution_data[0]}
Execution Date,{execution_data[1]}
Records Tested,{execution_data[2]}
Exceptions Found,{execution_data[3]}
Test Status,{execution_data[4]}
Duration (sec),{execution_data[5]}

EXCEPTIONS
Exception ID,Record Identifier,Description,Severity,Detection Timestamp,Status
"""
                    for exc in exceptions_data:
                        csv_data += f"{exc[0]},{exc[1]},\"{exc[2]}\",{exc[3]},{exc[4]},{exc[5]}\n"

                    st.download_button(
                        label="📥 Download Workpaper as CSV",
                        data=csv_data.encode('utf-8'),
                        file_name=f"workpaper_{control_id}.csv",
                        mime="text/csv"
                    )

        except Exception as e:
            st.error(f"Failed to generate workpaper: {str(e)}")

# Tab 3: Reports
with tab3:
    st.markdown("## Audit Reports")

    report_type = st.selectbox(
        "Select report type",
        options=[
            "Control Testing Summary",
            "Exception Report",
            "Control Catalog"
        ]
    )

    if st.button("Generate Report"):
        try:
            if report_type == "Control Testing Summary":
                st.markdown("### Control Testing Summary")

                data = ReportGenerator.generate_control_testing_summary()

                if data:
                    df = pd.DataFrame(data, columns=[
                        'Control ID', 'Executions', 'Passed', 'Failed', 'Errors',
                        'Total Exceptions', 'Latest Execution', 'Avg Duration'
                    ])

                    df['Latest Execution'] = df['Latest Execution'].apply(format_timestamp)
                    df['Pass Rate %'] = (df['Passed'] / df['Executions'] * 100).round(1)

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    # Export
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Control Testing Summary as CSV",
                        data=csv,
                        file_name="control_testing_summary.csv",
                        mime="text/csv"
                    )

            elif report_type == "Exception Report":
                st.markdown("### Exception Report")

                data = ReportGenerator.generate_exception_report()

                if data:
                    df = pd.DataFrame(data, columns=[
                        'Exception ID', 'Control ID', 'Execution ID', 'Record ID',
                        'Description', 'Severity', 'Detection', 'Status',
                        'Control Name', 'Control Objective'
                    ])

                    df['Detection'] = df['Detection'].apply(format_timestamp)

                    st.dataframe(
                        df[['Exception ID', 'Control ID', 'Record ID', 'Severity', 'Detection', 'Status']],
                        use_container_width=True,
                        height=400,
                        hide_index=True
                    )

                    # Export
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Exception Report as CSV",
                        data=csv,
                        file_name="exception_report.csv",
                        mime="text/csv"
                    )

            elif report_type == "Control Catalog":
                st.markdown("### Control Catalog")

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
                    df = pd.DataFrame(catalog_data, columns=[
                        'Control ID', 'Name', 'Objective', 'Risk',
                        'Owner', 'Frequency'
                    ])

                    st.dataframe(df, use_container_width=True, hide_index=True)

                    # Export
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Control Catalog as CSV",
                        data=csv,
                        file_name="control_catalog.csv",
                        mime="text/csv"
                    )

        except Exception as e:
            st.error(f"Failed to generate report: {str(e)}")
