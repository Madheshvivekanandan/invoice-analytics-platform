"""
Time-series trend charts.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def chart_monthly_invoice_volume(df: pd.DataFrame) -> go.Figure:
    """Line + bar: monthly invoice count over time."""
    if df.empty or "invoice_date" not in df.columns:
        return _empty_fig("No invoice date data yet")

    df = df.copy()
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    df = df.dropna(subset=["invoice_date"])
    monthly = (
        df.groupby(df["invoice_date"].dt.to_period("M"))
        .agg(count=("id", "count"), total=("total_amount", "sum"))
        .reset_index()
    )
    monthly["month"] = monthly["invoice_date"].dt.to_timestamp().dt.strftime("%b %Y")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly["month"], y=monthly["count"],
        name="Invoice Count", marker_color="#4A90D9", opacity=0.7,
        yaxis="y1",
    ))
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["total"],
        name="Total Amount ($)", mode="lines+markers",
        line=dict(color="#E24C4C", width=2),
        yaxis="y2",
    ))
    fig.update_layout(
        title="📈 Monthly Invoice Volume & Spend",
        xaxis_title="Month",
        yaxis=dict(title="Invoice Count", side="left"),
        yaxis2=dict(title="Total Amount (USD)", side="right", overlaying="y"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=60, l=60, r=60, b=40),
        hovermode="x unified",
    )
    return fig


def chart_daily_processing(df: pd.DataFrame) -> go.Figure:
    """Bar: daily document processing count."""
    if df.empty or "created_at" not in df.columns:
        return _empty_fig("No processing data yet")

    df = df.copy()
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    daily = df.groupby(df["created_at"].dt.date).size().reset_index(name="count")
    daily.columns = ["date", "count"]

    fig = px.bar(
        daily, x="date", y="count",
        title="📅 Daily Processing Volume",
        labels={"date": "Date", "count": "Documents Processed"},
        color="count",
        color_continuous_scale="Viridis",
    )
    fig.update_layout(
        coloraxis_showscale=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, l=40, r=20, b=40),
    )
    return fig


def chart_spend_trend(df: pd.DataFrame) -> go.Figure:
    """Area chart: cumulative spend over time."""
    if df.empty or "invoice_date" not in df.columns:
        return _empty_fig("No spend trend data yet")

    df = df.copy()
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    df = df.dropna(subset=["invoice_date", "total_amount"])
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(0)
    df = df.sort_values("invoice_date")
    df["cumulative"] = df["total_amount"].cumsum()

    fig = px.area(
        df, x="invoice_date", y="cumulative",
        title="📊 Cumulative Spend Over Time",
        labels={"invoice_date": "Date", "cumulative": "Cumulative Spend (USD)"},
        color_discrete_sequence=["#4A90D9"],
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, l=60, r=20, b=40),
    )
    return fig


def _empty_fig(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, xref="paper", yref="paper",
                       x=0.5, y=0.5, showarrow=False, font=dict(size=16, color="gray"))
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False), yaxis=dict(visible=False), height=300,
    )
    return fig
