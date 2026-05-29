"""
Spend & vendor analytics charts.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def chart_spend_by_vendor(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar: total spend per vendor."""
    if df.empty:
        return _empty_fig("No vendor spend data yet")
    df = df.sort_values("total_spend", ascending=True).tail(15)
    fig = px.bar(
        df, x="total_spend", y="vendor_name", orientation="h",
        title="💰 Total Spend by Vendor",
        labels={"total_spend": "Total Spend (USD)", "vendor_name": "Vendor"},
        color="total_spend",
        color_continuous_scale="Blues",
        text="total_spend",
    )
    fig.update_traces(texttemplate="$%{text:,.2f}", textposition="outside")
    fig.update_layout(
        coloraxis_showscale=False,
        yaxis_title=None,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=13),
        margin=dict(l=20, r=60, t=50, b=20),
    )
    return fig


def chart_top_vendors_treemap(df: pd.DataFrame) -> go.Figure:
    """Treemap of top vendors by invoice count and spend."""
    if df.empty:
        return _empty_fig("No vendor data yet")
    fig = px.treemap(
        df,
        path=["vendor_name"],
        values="total_spend",
        color="invoice_count",
        color_continuous_scale="Teal",
        title="🌳 Vendor Spend Treemap",
        hover_data={"invoice_count": True, "total_spend": ":.2f"},
    )
    fig.update_traces(textinfo="label+value+percent root")
    fig.update_layout(margin=dict(t=50, l=10, r=10, b=10))
    return fig


def chart_invoice_count_by_vendor(df: pd.DataFrame) -> go.Figure:
    """Pie chart: invoice count per vendor."""
    if df.empty:
        return _empty_fig("No data yet")
    top = df.sort_values("invoice_count", ascending=False).head(10)
    fig = px.pie(
        top, names="vendor_name", values="invoice_count",
        title="📊 Invoice Volume by Vendor",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(
        legend=dict(orientation="v", yanchor="middle", y=0.5),
        margin=dict(t=50, l=10, r=10, b=10),
    )
    return fig


def _empty_fig(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, xref="paper", yref="paper",
                       x=0.5, y=0.5, showarrow=False, font=dict(size=16, color="gray"))
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        height=300,
    )
    return fig
