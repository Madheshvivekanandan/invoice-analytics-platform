"""
Data quality, confidence, and distribution charts.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from collections import Counter


def chart_amount_distribution(df: pd.DataFrame) -> go.Figure:
    """Histogram of invoice amounts."""
    if df.empty or "total_amount" not in df.columns:
        return _empty_fig("No amount data yet")
    df = df.copy()
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").dropna()
    df = df.dropna(subset=["total_amount"])
    if df.empty:
        return _empty_fig("No valid amount data")
    fig = px.histogram(
        df, x="total_amount", nbins=20,
        title="💵 Invoice Amount Distribution",
        labels={"total_amount": "Invoice Amount (USD)", "count": "Number of Invoices"},
        color_discrete_sequence=["#4A90D9"],
    )
    fig.add_vline(
        x=df["total_amount"].median(),
        line_dash="dash", line_color="#E24C4C",
        annotation_text=f"Median: ${df['total_amount'].median():,.0f}",
        annotation_position="top right",
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, l=40, r=20, b=40), bargap=0.1,
    )
    return fig


def chart_processing_success_rate(stats: dict) -> go.Figure:
    """Donut chart: success vs failed processing."""
    success = stats.get("success_count", 0)
    failed  = stats.get("failed_count", 0)
    total   = success + failed

    if total == 0:
        return _empty_fig("No processing data yet")

    fig = go.Figure(go.Pie(
        labels=["✅ Success", "❌ Failed"],
        values=[success, failed],
        hole=0.55,
        marker_colors=["#2ECC71", "#E74C3C"],
        textinfo="label+percent",
        pull=[0, 0.05],
    ))
    fig.update_layout(
        title="⚙️ Processing Success Rate",
        annotations=[dict(text=f"{total}<br>Total", x=0.5, y=0.5,
                          font_size=16, showarrow=False)],
        margin=dict(t=60, l=20, r=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def chart_confidence_scores(extractions: list) -> go.Figure:
    """Box plot of confidence scores per entity type."""
    if not extractions:
        return _empty_fig("No extraction data yet")

    records = []
    for ext in extractions:
        scores = ext.get("confidence_scores", {})
        for field, score in scores.items():
            if score and score > 0:
                records.append({"field": field, "score": float(score)})

    if not records:
        return _empty_fig("No confidence data yet")

    df = pd.DataFrame(records)
    fig = px.box(
        df, x="field", y="score",
        title="🎯 Extraction Confidence Scores by Field",
        labels={"field": "Entity Field", "score": "Confidence Score"},
        color="field",
        color_discrete_sequence=px.colors.qualitative.Set2,
        points="all",
    )
    fig.update_layout(
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, l=40, r=20, b=60),
        yaxis=dict(range=[0, 1]),
    )
    return fig


def chart_missing_fields(extractions: list) -> go.Figure:
    """Bar chart: which fields are missing most frequently."""
    if not extractions:
        return _empty_fig("No extraction data yet")

    counter: Counter = Counter()
    for ext in extractions:
        for f in ext.get("missing_fields", []):
            counter[f] += 1

    if not counter:
        return _empty_fig("🎉 No missing fields detected!")

    df = pd.DataFrame(counter.items(), columns=["field", "count"])
    df = df.sort_values("count", ascending=False)

    fig = px.bar(
        df, x="field", y="count",
        title="⚠️ Missing Fields Frequency",
        labels={"field": "Field", "count": "Missing Count"},
        color="count",
        color_continuous_scale="Reds",
        text="count",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        coloraxis_showscale=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, l=40, r=20, b=60),
    )
    return fig


def chart_quality_score_gauge(avg_quality: float) -> go.Figure:
    """Gauge chart for average extraction quality."""
    color = "#2ECC71" if avg_quality >= 75 else ("#F39C12" if avg_quality >= 50 else "#E74C3C")
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=avg_quality,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "📋 Avg. Extraction Quality Score", "font": {"size": 16}},
        delta={"reference": 75, "increasing": {"color": "#2ECC71"}, "decreasing": {"color": "#E74C3C"}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": color},
            "bgcolor": "white",
            "borderwidth": 2,
            "steps": [
                {"range": [0,  50], "color": "#FADBD8"},
                {"range": [50, 75], "color": "#FDEBD0"},
                {"range": [75, 100], "color": "#D5F5E3"},
            ],
            "threshold": {
                "line": {"color": "#2C3E50", "width": 3},
                "thickness": 0.75,
                "value": 75,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=40, l=20, r=20, b=20),
        height=280,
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
