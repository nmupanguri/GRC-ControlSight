import streamlit as st
from datetime import datetime


def display_metric_card(col, label: str, value, suffix: str = "", color: str = "#3498db"):
    """
    Display a metric card with label and value.

    Args:
        col: Streamlit column object
        label: Metric label
        value: Metric value
        suffix: Optional suffix (%, $, etc.)
        color: Card color (hex)
    """
    with col:
        st.markdown(f"""
        <div style="
            background-color: {color};
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        ">
            <p style="color: white; font-size: 14px; margin: 0; opacity: 0.9;">
                {label}
            </p>
            <p style="color: white; font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">
                {value}{suffix}
            </p>
        </div>
        """, unsafe_allow_html=True)


def display_control_summary_metrics(summary_data):
    """
    Display control summary metrics in a row.

    Args:
        summary_data: Tuple from EvidenceCollector.get_control_summary()
    """
    if summary_data is None:
        st.warning("No control data available")
        return

    total, passed, failed, error, executions, total_exceptions, latest = summary_data

    passed = passed or 0
    failed = failed or 0
    error = error or 0

    col1, col2, col3, col4, col5 = st.columns(5)

    display_metric_card(col1, "Total Controls", total or 0, color="#34495e")
    display_metric_card(col2, "Passed", passed, color="#2ecc71")
    display_metric_card(col3, "Failed", failed, color="#e74c3c")
    display_metric_card(col4, "Errors", error, color="#f39c12")
    display_metric_card(col5, "Total Exceptions", total_exceptions or 0, color="#9b59b6")


def display_control_effectiveness_metrics(effectiveness):
    """
    Display control effectiveness metrics.

    Args:
        effectiveness: Dict from create_control_effectiveness_chart()
    """
    col1, col2, col3, col4 = st.columns(4)

    display_metric_card(col1, "Pass Rate", f"{effectiveness.get('pass_rate', 0)}%", color="#2ecc71")
    display_metric_card(col2, "Fail Rate", f"{effectiveness.get('fail_rate', 0)}%", color="#e74c3c")
    display_metric_card(col3, "Error Rate", f"{effectiveness.get('error_rate', 0)}%", color="#f39c12")
    display_metric_card(col4, "Total Executions", effectiveness.get('total_executions', 0), color="#3498db")


def format_timestamp(ts):
    """Format a timestamp for display."""
    if ts is None:
        return "Never"
    if isinstance(ts, str):
        return ts
    return ts.strftime("%Y-%m-%d %H:%M:%S")


def get_status_badge_color(status: str) -> str:
    """Get color for control status badge."""
    status_colors = {
        'PASS': '#2ecc71',
        'FAIL': '#e74c3c',
        'ERROR': '#f39c12',
        'NOT_TESTED': '#95a5a6'
    }
    return status_colors.get(status, '#95a5a6')


def display_status_badge(status: str):
    """Display a colored status badge."""
    color = get_status_badge_color(status)
    st.markdown(f"""
    <span style="
        background-color: {color};
        color: white;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: bold;
    ">{status}</span>
    """, unsafe_allow_html=True)


def get_severity_color(severity: str) -> str:
    """Get color for exception severity."""
    severity_colors = {
        'LOW': '#3498db',
        'MEDIUM': '#f39c12',
        'HIGH': '#e74c3c',
        'CRITICAL': '#c0392b'
    }
    return severity_colors.get(severity, '#95a5a6')


def display_severity_badge(severity: str):
    """Display a colored severity badge."""
    color = get_severity_color(severity)
    st.markdown(f"""
    <span style="
        background-color: {color};
        color: white;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: bold;
    ">{severity}</span>
    """, unsafe_allow_html=True)
