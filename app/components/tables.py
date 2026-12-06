import streamlit as st
import pandas as pd
from .metrics import format_timestamp, display_status_badge, display_severity_badge


def display_control_catalog_table(catalog_data):
    """
    Display control catalog as an interactive table.

    Args:
        catalog_data: List of tuples from database query
    """
    if not catalog_data:
        st.info("No controls found")
        return

    df = pd.DataFrame(catalog_data, columns=[
        'Control ID', 'Name', 'Objective', 'Risk', 'Owner', 'Frequency'
    ])

    st.dataframe(
        df,
        use_container_width=True,
        height=400,
        column_config={
            'Control ID': st.column_config.TextColumn(width='small'),
            'Name': st.column_config.TextColumn(width='medium'),
            'Objective': st.column_config.TextColumn(width='large'),
            'Risk': st.column_config.TextColumn(width='medium'),
            'Owner': st.column_config.TextColumn(width='small'),
            'Frequency': st.column_config.TextColumn(width='small'),
        }
    )


def display_execution_history_table(execution_data):
    """
    Display execution history as an interactive table.

    Args:
        execution_data: List of tuples from database query
    """
    if not execution_data:
        st.info("No execution history found")
        return

    df = pd.DataFrame(execution_data, columns=[
        'Execution ID', 'Control ID', 'Timestamp', 'Records Tested',
        'Exceptions Found', 'Status', 'Duration (sec)', 'Evidence Ref'
    ])

    # Format timestamp column
    df['Timestamp'] = df['Timestamp'].apply(format_timestamp)

    st.dataframe(
        df,
        use_container_width=True,
        height=400,
        column_config={
            'Execution ID': st.column_config.NumberColumn(width='small'),
            'Control ID': st.column_config.TextColumn(width='small'),
            'Timestamp': st.column_config.TextColumn(width='medium'),
            'Records Tested': st.column_config.NumberColumn(width='small'),
            'Exceptions Found': st.column_config.NumberColumn(width='small'),
            'Status': st.column_config.TextColumn(width='small'),
            'Duration (sec)': st.column_config.NumberColumn(width='small'),
            'Evidence Ref': st.column_config.TextColumn(width='medium'),
        },
        hide_index=True
    )


def display_exceptions_table(exception_data, show_actions: bool = True):
    """
    Display exceptions as an interactive filterable table.

    Args:
        exception_data: List of tuples from database query
        show_actions: Whether to show action columns
    """
    if not exception_data:
        st.info("No exceptions found")
        return

    df = pd.DataFrame(exception_data, columns=[
        'Exception ID', 'Control ID', 'Execution ID', 'Record ID',
        'Description', 'Severity', 'Detection Date', 'Status'
    ])

    # Format date column
    df['Detection Date'] = df['Detection Date'].apply(format_timestamp)

    st.dataframe(
        df,
        use_container_width=True,
        height=400,
        column_config={
            'Exception ID': st.column_config.NumberColumn(width='small'),
            'Control ID': st.column_config.TextColumn(width='small'),
            'Execution ID': st.column_config.NumberColumn(width='small'),
            'Record ID': st.column_config.TextColumn(width='medium'),
            'Description': st.column_config.TextColumn(width='large'),
            'Severity': st.column_config.TextColumn(width='small'),
            'Detection Date': st.column_config.TextColumn(width='medium'),
            'Status': st.column_config.TextColumn(width='small'),
        },
        hide_index=True
    )


def create_exception_filter_form():
    """
    Create a form for filtering exceptions.

    Returns:
        dict: Filter criteria
    """
    st.subheader("Filter Exceptions")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        control_filter = st.multiselect(
            "Control ID",
            options=['DATA-001', 'DATA-002', 'DATA-003', 'ACCESS-001'],
            key='control_filter'
        )

    with col2:
        severity_filter = st.multiselect(
            "Severity",
            options=['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'],
            key='severity_filter'
        )

    with col3:
        status_filter = st.multiselect(
            "Status",
            options=['OPEN', 'CLOSED', 'ACKNOWLEDGED'],
            key='status_filter'
        )

    with col4:
        date_range = st.date_input(
            "Detection Date Range",
            value=None,
            key='date_range'
        )

    return {
        'controls': control_filter if control_filter else None,
        'severities': severity_filter if severity_filter else None,
        'statuses': status_filter if status_filter else None,
        'date_range': date_range
    }


def build_exception_filter_query(filters):
    """
    Build SQL WHERE clause from filter criteria.

    Args:
        filters: Filter dict from create_exception_filter_form()

    Returns:
        str: WHERE clause
    """
    conditions = []

    if filters['controls']:
        controls_str = "', '".join(filters['controls'])
        conditions.append(f"control_id IN ('{controls_str}')")

    if filters['severities']:
        severities_str = "', '".join(filters['severities'])
        conditions.append(f"severity IN ('{severities_str}')")

    if filters['statuses']:
        statuses_str = "', '".join(filters['statuses'])
        conditions.append(f"exception_status IN ('{statuses_str}')")

    if conditions:
        return " AND ".join(conditions)
    return ""


def export_exceptions_csv(exception_data):
    """
    Prepare exceptions for CSV export.

    Args:
        exception_data: DataFrame with exception records

    Returns:
        bytes: CSV file content
    """
    return exception_data.to_csv(index=False).encode('utf-8')


def export_control_workpaper(execution_data, exceptions_data):
    """
    Generate a control testing workpaper for export.

    Args:
        execution_data: Execution record
        exceptions_data: Associated exceptions

    Returns:
        str: Formatted workpaper content
    """
    workpaper = f"""
CONTROL TESTING WORKPAPER
Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}

EXECUTION DETAILS
================
Execution ID: {execution_data[0]}
Control ID: {execution_data[1]}
Execution Date: {execution_data[2]}
Records Tested: {execution_data[3]}
Exceptions Found: {execution_data[4]}
Test Status: {execution_data[5]}
Execution Duration: {execution_data[6]} seconds
Evidence Reference: {execution_data[7]}

EXCEPTIONS IDENTIFIED: {len(exceptions_data)}
========================
"""
    for exc in exceptions_data:
        workpaper += f"""
Exception ID: {exc[0]}
Description: {exc[4]}
Severity: {exc[5]}
Record Identifier: {exc[3]}
Detection Date: {exc[6]}
Status: {exc[7]}
---
"""
    return workpaper
