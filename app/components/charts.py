import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta


def create_control_status_pie(summary_data):
    """
    Create a pie chart showing control status distribution.

    Args:
        summary_data: Tuple from EvidenceCollector.get_control_summary()
        (total_controls, passed, failed, error, executions, exceptions, latest)
    """
    if summary_data is None:
        return go.Figure().add_annotation(text="No data available")

    total, passed, failed, error, executions, total_exceptions, latest = summary_data

    # Map to passed vs failed for pie chart
    passed_count = passed or 0
    failed_count = failed or 0
    error_count = error or 0

    fig = go.Figure(data=[go.Pie(
        labels=['Passed', 'Failed', 'Error'],
        values=[passed_count, failed_count, error_count],
        marker=dict(colors=['#2ecc71', '#e74c3c', '#f39c12']),
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>'
    )])

    fig.update_layout(
        title='Control Status Distribution',
        height=400,
        margin=dict(l=0, r=0, t=40, b=0),
        showlegend=True
    )

    return fig


def create_exceptions_by_control_chart(exceptions_df):
    """
    Create a horizontal bar chart showing exception count by control.

    Args:
        exceptions_df: DataFrame with columns 'control_id' and exception counts
    """
    if exceptions_df.empty:
        return go.Figure().add_annotation(text="No exceptions found")

    # Group exceptions by control
    exc_by_control = exceptions_df.groupby('control_id').size().reset_index(name='count')
    exc_by_control = exc_by_control.sort_values('count', ascending=True)

    fig = go.Figure(data=[go.Bar(
        y=exc_by_control['control_id'],
        x=exc_by_control['count'],
        orientation='h',
        marker=dict(color='#e74c3c'),
        text=exc_by_control['count'],
        textposition='auto',
        hovertemplate='<b>%{y}</b><br>Exceptions: %{x}<extra></extra>'
    )])

    fig.update_layout(
        title='Exceptions by Control',
        xaxis_title='Count',
        yaxis_title='Control ID',
        height=300,
        margin=dict(l=100, r=0, t=40, b=0),
        showlegend=False
    )

    return fig


def create_exceptions_by_severity_chart(exceptions_df):
    """
    Create a bar chart showing exception distribution by severity.

    Args:
        exceptions_df: DataFrame with 'severity' column
    """
    if exceptions_df.empty:
        return go.Figure().add_annotation(text="No exceptions found")

    severity_colors = {
        'LOW': '#3498db',
        'MEDIUM': '#f39c12',
        'HIGH': '#e74c3c',
        'CRITICAL': '#c0392b'
    }

    severity_order = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
    exc_by_severity = exceptions_df['severity'].value_counts().reindex(severity_order, fill_value=0)

    fig = go.Figure(data=[go.Bar(
        x=exc_by_severity.index,
        y=exc_by_severity.values,
        marker=dict(color=[severity_colors.get(s, '#95a5a6') for s in exc_by_severity.index]),
        text=exc_by_severity.values,
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
    )])

    fig.update_layout(
        title='Exceptions by Severity',
        xaxis_title='Severity',
        yaxis_title='Count',
        height=300,
        margin=dict(l=50, r=0, t=40, b=0),
        showlegend=False
    )

    return fig


def create_execution_timeline_chart(execution_df):
    """
    Create a line chart showing execution frequency and exception trends over time.

    Args:
        execution_df: DataFrame with 'execution_timestamp' and 'exceptions_found' columns
    """
    if execution_df.empty:
        return go.Figure().add_annotation(text="No execution history available")

    # Ensure datetime type
    execution_df['execution_timestamp'] = pd.to_datetime(execution_df['execution_timestamp'])
    execution_df = execution_df.sort_values('execution_timestamp')

    fig = go.Figure()

    # Add line for exception count
    fig.add_trace(go.Scatter(
        x=execution_df['execution_timestamp'],
        y=execution_df['exceptions_found'],
        mode='lines+markers',
        name='Exceptions Found',
        line=dict(color='#e74c3c', width=2),
        marker=dict(size=6),
        hovertemplate='<b>%{x|%Y-%m-%d %H:%M}</b><br>Exceptions: %{y}<extra></extra>'
    ))

    fig.update_layout(
        title='Control Test Execution Timeline',
        xaxis_title='Execution Date',
        yaxis_title='Exception Count',
        height=350,
        hovermode='x unified',
        margin=dict(l=50, r=0, t=40, b=50)
    )

    return fig


def create_control_effectiveness_chart(summary_data):
    """
    Create metrics showing control effectiveness.

    Args:
        summary_data: Tuple from EvidenceCollector.get_control_summary()
    """
    if summary_data is None:
        return {}

    total, passed, failed, error, executions, total_exceptions, latest = summary_data

    passed = passed or 0
    failed = failed or 0
    error = error or 0
    total_controls = (passed + failed + error) or 1

    effectiveness = {
        'pass_rate': round((passed / total_controls * 100), 1) if total_controls > 0 else 0,
        'fail_rate': round((failed / total_controls * 100), 1) if total_controls > 0 else 0,
        'error_rate': round((error / total_controls * 100), 1) if total_controls > 0 else 0,
        'total_controls': total_controls,
        'total_exceptions': total_exceptions or 0,
        'total_executions': executions or 0,
        'latest_execution': latest
    }

    return effectiveness


def create_exception_trend_chart(execution_df):
    """
    Create a time-series chart showing exception trends.

    Args:
        execution_df: DataFrame with execution history
    """
    if execution_df.empty:
        return go.Figure().add_annotation(text="No data available")

    execution_df['execution_timestamp'] = pd.to_datetime(execution_df['execution_timestamp'])
    execution_df = execution_df.sort_values('execution_timestamp')

    # Calculate rolling average
    execution_df['exception_avg'] = execution_df['exceptions_found'].rolling(window=3, min_periods=1).mean()

    fig = go.Figure()

    # Add actual exceptions
    fig.add_trace(go.Scatter(
        x=execution_df['execution_timestamp'],
        y=execution_df['exceptions_found'],
        mode='markers',
        name='Actual',
        marker=dict(color='#3498db', size=6),
        hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Exceptions: %{y}<extra></extra>'
    ))

    # Add trend line
    fig.add_trace(go.Scatter(
        x=execution_df['execution_timestamp'],
        y=execution_df['exception_avg'],
        mode='lines',
        name='3-Run Average',
        line=dict(color='#e74c3c', width=2, dash='dash'),
        hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Avg: %{y:.0f}<extra></extra>'
    ))

    fig.update_layout(
        title='Exception Trend Analysis',
        xaxis_title='Execution Date',
        yaxis_title='Exception Count',
        height=350,
        hovermode='x unified',
        margin=dict(l=50, r=0, t=40, b=50)
    )

    return fig
