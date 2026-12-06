import streamlit as st
import pandas as pd
from sqlalchemy import text
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from grc_assurance.database import db
from components.charts import create_execution_timeline_chart, create_exception_trend_chart

st.set_page_config(page_title="Continuous Assurance", page_icon="📈", layout="wide")

# Initialize database
if 'db_connected' not in st.session_state:
    try:
        db.connect()
        st.session_state.db_connected = True
    except Exception as e:
        st.error(f"Database connection failed: {str(e)}")
        st.session_state.db_connected = False

st.title("📈 Continuous Assurance")

if not st.session_state.db_connected:
    st.error("Database not connected")
    st.stop()

# Timeline and trend analysis
st.markdown("## Execution Timeline and Trends")

try:
    # Get execution history
    exec_query = text("""
        SELECT
            execution_timestamp,
            exceptions_found
        FROM grc_assurance.assurance_execution
        ORDER BY execution_timestamp DESC
        LIMIT 50
    """)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(exec_query)
        exec_data = result.fetchall()

    if exec_data:
        exec_df = pd.DataFrame(exec_data, columns=['execution_timestamp', 'exceptions_found'])
        exec_df['execution_timestamp'] = pd.to_datetime(exec_df['execution_timestamp'])
        exec_df = exec_df.sort_values('execution_timestamp')

        # Timeline chart
        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(
                create_execution_timeline_chart(exec_df),
                use_container_width=True
            )

        with col2:
            st.plotly_chart(
                create_exception_trend_chart(exec_df),
                use_container_width=True
            )

        # Statistics
        st.markdown("## Execution Statistics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            avg_exceptions = exec_df['exceptions_found'].mean()
            st.metric("Avg Exceptions per Run", f"{avg_exceptions:.1f}")

        with col2:
            max_exceptions = exec_df['exceptions_found'].max()
            st.metric("Max Exceptions", int(max_exceptions))

        with col3:
            min_exceptions = exec_df['exceptions_found'].min()
            st.metric("Min Exceptions", int(min_exceptions))

        with col4:
            total_runs = len(exec_df)
            st.metric("Total Executions", total_runs)

    else:
        st.info("No execution history available")

except Exception as e:
    st.error(f"Failed to load execution timeline: {str(e)}")

# Control-specific trends
st.markdown("## Control Effectiveness Over Time")

try:
    # Get control-specific data
    control_query = text("""
        SELECT
            control_id,
            COUNT(*) as execution_count,
            SUM(CASE WHEN test_status = 'PASS' THEN 1 ELSE 0 END) as pass_count,
            SUM(CASE WHEN test_status = 'FAIL' THEN 1 ELSE 0 END) as fail_count,
            SUM(CASE WHEN test_status = 'ERROR' THEN 1 ELSE 0 END) as error_count,
            AVG(exceptions_found) as avg_exceptions,
            MAX(exceptions_found) as max_exceptions
        FROM grc_assurance.assurance_execution
        GROUP BY control_id
        ORDER BY control_id
    """)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(control_query)
        control_data = result.fetchall()

    if control_data:
        df = pd.DataFrame(control_data, columns=[
            'Control ID', 'Executions', 'Passed', 'Failed', 'Errors',
            'Avg Exceptions', 'Max Exceptions'
        ])

        # Calculate percentages
        df['Pass Rate %'] = (df['Passed'] / df['Executions'] * 100).round(1)
        df['Fail Rate %'] = (df['Failed'] / df['Executions'] * 100).round(1)

        st.dataframe(
            df[['Control ID', 'Executions', 'Pass Rate %', 'Fail Rate %', 'Avg Exceptions', 'Max Exceptions']],
            use_container_width=True,
            hide_index=True
        )

        # Control effectiveness matrix
        st.markdown("## Control Effectiveness Matrix")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Pass Rates by Control")
            pass_data = df[['Control ID', 'Pass Rate %']].sort_values('Pass Rate %', ascending=False)
            st.bar_chart(pass_data.set_index('Control ID'), use_container_width=True)

        with col2:
            st.markdown("### Average Exceptions by Control")
            exc_data = df[['Control ID', 'Avg Exceptions']].sort_values('Avg Exceptions', ascending=False)
            st.bar_chart(exc_data.set_index('Control ID'), use_container_width=True)

    else:
        st.info("No control execution data available")

except Exception as e:
    st.error(f"Failed to load control effectiveness data: {str(e)}")

# Exception trends by severity
st.markdown("## Exception Trends by Severity")

try:
    severity_query = text("""
        SELECT
            DATE(e.detection_timestamp) as detection_date,
            e.severity,
            COUNT(*) as count
        FROM grc_assurance.exception e
        GROUP BY DATE(e.detection_timestamp), e.severity
        ORDER BY detection_date DESC
        LIMIT 30
    """)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(severity_query)
        severity_data = result.fetchall()

    if severity_data:
        severity_df = pd.DataFrame(severity_data, columns=['Date', 'Severity', 'Count'])
        severity_df['Date'] = pd.to_datetime(severity_df['Date'])

        # Pivot for better visualization
        pivot_df = severity_df.pivot_table(
            index='Date',
            columns='Severity',
            values='Count',
            fill_value=0
        )

        st.line_chart(pivot_df)

        # Summary by severity
        st.markdown("### Total Exceptions by Severity")
        severity_summary = severity_df.groupby('Severity')['Count'].sum().sort_values(ascending=False)
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            critical = severity_summary.get('CRITICAL', 0)
            st.metric("Critical", int(critical))

        with col2:
            high = severity_summary.get('HIGH', 0)
            st.metric("High", int(high))

        with col3:
            medium = severity_summary.get('MEDIUM', 0)
            st.metric("Medium", int(medium))

        with col4:
            low = severity_summary.get('LOW', 0)
            st.metric("Low", int(low))

    else:
        st.info("No exception severity data available")

except Exception as e:
    st.warning(f"Could not load exception severity trends: {str(e)}")

# Testing frequency
st.markdown("## Testing Frequency")

try:
    frequency_query = text("""
        SELECT
            DATE(execution_timestamp) as execution_date,
            COUNT(DISTINCT control_id) as controls_tested,
            COUNT(*) as total_executions
        FROM grc_assurance.assurance_execution
        GROUP BY DATE(execution_timestamp)
        ORDER BY execution_date DESC
        LIMIT 30
    """)

    with db.assurance_engine.connect() as conn:
        result = conn.execute(frequency_query)
        frequency_data = result.fetchall()

    if frequency_data:
        freq_df = pd.DataFrame(frequency_data, columns=['Date', 'Controls Tested', 'Total Executions'])
        freq_df['Date'] = pd.to_datetime(freq_df['Date'])

        st.bar_chart(freq_df.set_index('Date'), use_container_width=True)

    else:
        st.info("No testing frequency data available")

except Exception as e:
    st.warning(f"Could not load testing frequency: {str(e)}")
