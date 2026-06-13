"""Shared Plotly chart utilities — mini gauge and probability color helpers."""
from __future__ import annotations
import plotly.graph_objects as go


def prob_color(pct: int) -> str:
    return "#3fb950" if pct >= 65 else "#d29922" if pct >= 45 else "#f85149"


def plotly_mini_gauge(pct: int, size: int = 100) -> go.Figure:
    """
    Compact Plotly donut chart for win probability.
    Use with: st.plotly_chart(fig, use_container_width=False, config={'displayModeBar': False})
    """
    color = prob_color(pct)
    fig = go.Figure(go.Pie(
        values=[pct, 100 - pct],
        hole=0.65,
        marker_colors=[color, "#21262d"],
        textinfo="none",
        hoverinfo="skip",
        direction="clockwise",
        sort=False,
    ))
    fig.add_annotation(
        text=f"<b>{pct}%</b>",
        x=0.5, y=0.5,
        font=dict(size=max(11, size // 8), color=color, family="Inter, Segoe UI, sans-serif"),
        showarrow=False,
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=size,
        width=size,
    )
    return fig


_GAUGE_CFG = {"displayModeBar": False, "staticPlot": True}
