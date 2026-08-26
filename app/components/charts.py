"""
App components — charts (premium dark theme)
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio
from typing import List, Any

# Apply dark plotly theme globally
pio.templates.default = "plotly_dark"

_DARK_LAYOUT = dict(
    paper_bgcolor="rgba(13,13,26,0.95)",
    plot_bgcolor="rgba(13,13,26,0.0)",
    font=dict(family="Inter, sans-serif", color="#94a3b8"),
    title_font=dict(family="Inter, sans-serif", color="#e2e8f0", size=15),
    legend=dict(
        bgcolor="rgba(255,255,255,0.04)",
        bordercolor="rgba(108,99,255,0.25)",
        borderwidth=1,
    ),
    xaxis=dict(gridcolor="rgba(108,99,255,0.12)", linecolor="rgba(108,99,255,0.2)"),
    yaxis=dict(gridcolor="rgba(108,99,255,0.12)", linecolor="rgba(108,99,255,0.2)"),
    margin=dict(l=40, r=20, t=50, b=40),
)


def _apply_dark_theme(fig: go.Figure) -> go.Figure:
    """Apply the unified dark glassmorphism theme to any Plotly figure."""
    fig.update_layout(**_DARK_LAYOUT)
    return fig


def render_charts(charts: List[Any]) -> None:
    """Render a list of Plotly figures with dark theme inside styled containers."""
    if not charts:
        return
    for fig in charts:
        if isinstance(fig, go.Figure):
            _apply_dark_theme(fig)
            st.markdown("""
<div style="background:rgba(255,255,255,0.02);border:1px solid rgba(108,99,255,0.2);
     border-radius:16px;padding:4px;margin-bottom:12px;overflow:hidden;">
""", unsafe_allow_html=True)
            st.plotly_chart(fig, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)
