import streamlit as st
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from grc_assurance.database import db
from grc_assurance.evidence import EvidenceCollector
from components.metrics import (
    display_control_summary_metrics,
    display_control_effectiveness_metrics,
    format_timestamp
)
from components.charts import (
    create_control_status_pie,
    create_exceptions_by_control_chart,
    create_control_effectiveness_chart,
    create_execution_timeline_chart
)

st.set_page_config(
    page_title="ControlSight",
    page_icon="📊",
    layout="wide"
)

# Initialize database connection
if 'db_connected' not in st.session_state:
    try:
        db.connect()
        st.session_state.db_connected = True
    except Exception as e:
        st.error(f"Database connection failed: {str(e)}")
        st.session_state.db_connected = False

st.title("🔍 ControlSight")
st.markdown("*Automated IT Audit and Continuous Assurance Platform*")

# Sidebar
with st.sidebar:
    st.markdown("### About ControlSight")
    st.markdown("""
    ControlSight is a professional IT audit automation platform demonstrating:

    - **SQL-based control testing** using MySQL
    - **Automated evidence collection**
    - **Data analytics** with Python & Pandas
    - **Interactive visualizations** with Plotly
    - **Continuous assurance** via repeatable testing

    **Phase 2 Complete**: All 4 core controls implemented and tested.
    """)

if not st.session_state.db_connected:
    st.error("⚠️ Database connection failed. Please check configuration.")
    st.stop()

# Get control summary
try:
    summary_data = EvidenceCollector.get_control_summary()
except Exception as e:
    st.error(f"Failed to load control data: {str(e)}")
    summary_data = None

# Main dashboard
st.markdown("## Control Testing Dashboard")

# Key Metrics Row
if summary_data:
    st.markdown("### Key Metrics")
    display_control_summary_metrics(summary_data)

    # Control Effectiveness Row
    effectiveness = create_control_effectiveness_chart(summary_data)
    st.markdown("### Control Effectiveness")
    display_control_effectiveness_metrics(effectiveness)

    # Latest Execution Info
    latest_exec = summary_data[6]
    if latest_exec:
        st.markdown(f"**Latest Execution:** {format_timestamp(latest_exec)}")

    # Charts Row
    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            create_control_status_pie(summary_data),
            use_container_width=True
        )

    with col2:
        # Get execution history for exception trend
        try:
            from sqlalchemy import text
            query = text("""
                SELECT execution_timestamp, exceptions_found
                FROM grc_assurance.assurance_execution
                ORDER BY execution_timestamp DESC
                LIMIT 20
            """)
            with db.assurance_engine.connect() as conn:
                result = conn.execute(query)
                exec_data = result.fetchall()

            if exec_data:
                import pandas as pd
                exec_df = pd.DataFrame(exec_data, columns=['execution_timestamp', 'exceptions_found'])
                st.plotly_chart(
                    create_execution_timeline_chart(exec_df),
                    use_container_width=True
                )
        except Exception as e:
            st.warning(f"Could not load execution timeline: {str(e)}")

    # Exception Summary
    st.markdown("### Exception Summary")
    try:
        exception_query = text("""
            SELECT control_id, severity, COUNT(*) as count
            FROM grc_assurance.exception
            WHERE exception_status = 'OPEN'
            GROUP BY control_id, severity
            ORDER BY control_id
        """)

        with db.assurance_engine.connect() as conn:
            result = conn.execute(exception_query)
            exc_data = result.fetchall()

        if exc_data:
            import pandas as pd
            exc_df = pd.DataFrame(exc_data, columns=['control_id', 'severity', 'count'])

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Exceptions by Control")
                st.dataframe(
                    exc_df[['control_id', 'count']].groupby('control_id')['count'].sum().reset_index(),
                    use_container_width=True,
                    hide_index=True
                )

            with col2:
                st.markdown("#### Exceptions by Severity")
                st.dataframe(
                    exc_df[['severity', 'count']].groupby('severity')['count'].sum().reset_index(),
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.success("✅ No open exceptions found!")

    except Exception as e:
        st.warning(f"Could not load exception summary: {str(e)}")

else:
    st.info("📊 No control data available. Run controls from Control Testing page.")

# Footer
st.markdown("---")
st.markdown("""
### Quick Start
1. **Control Overview** - View all defined controls
2. **Control Testing** - Execute tests and view results
3. **Exception Management** - Review and filter exceptions
4. **Continuous Assurance** - Track trends and effectiveness
5. **Evidence Explorer** - Download reports and workpapers
""")
