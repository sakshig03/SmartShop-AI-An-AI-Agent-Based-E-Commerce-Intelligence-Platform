"""
Services Layer — Chart Service
================================
Builds Plotly figures from product data.
Returns Plotly Figure objects — never text.
No LLM here.
"""

from typing import List, Dict, Any, Optional

import plotly.graph_objects as go
import plotly.express as px


def price_comparison_chart(
    products: List[Dict[str, Any]],
    title: str = "Price Comparison",
) -> go.Figure:
    """Bar chart comparing product prices."""
    if not products:
        return _empty_chart("No products to chart.")

    names  = [p.get("name", "")[:30] for p in products]
    prices = [p.get("price", 0) for p in products]
    colors = px.colors.qualitative.Set2[:len(products)]

    fig = go.Figure(go.Bar(
        x=names,
        y=prices,
        marker_color=colors,
        text=[f"₹{p:,.0f}" for p in prices],
        textposition="outside",
    ))
    fig.update_layout(
        title=title,
        xaxis_title="Product",
        yaxis_title="Price (₹)",
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(17,17,17,0.9)",
        font=dict(family="Inter, sans-serif", color="#e0e0e0"),
    )
    return fig


def rating_chart(
    products: List[Dict[str, Any]],
    title: str = "Ratings Comparison",
) -> go.Figure:
    """Horizontal bar chart showing product ratings."""
    if not products:
        return _empty_chart("No products to chart.")

    names   = [p.get("name", "")[:30] for p in products]
    ratings = [p.get("rating", 0) for p in products]

    fig = go.Figure(go.Bar(
        y=names,
        x=ratings,
        orientation="h",
        marker_color="#6C63FF",
        text=[f"{r:.1f} ⭐" for r in ratings],
        textposition="outside",
    ))
    fig.update_layout(
        title=title,
        xaxis_title="Rating",
        xaxis_range=[0, 5.5],
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(17,17,17,0.9)",
        font=dict(family="Inter, sans-serif", color="#e0e0e0"),
    )
    return fig


def forecast_chart(
    forecast: Dict[str, Any],
    title: str = "Price Forecast",
) -> go.Figure:
    """Line chart showing price forecast over time."""
    prices = forecast.get("forecast_prices", [])
    if not prices:
        return _empty_chart("No forecast data.")

    days = list(range(1, len(prices) + 1))
    trend = forecast.get("trend", "stable")
    color = "#FF6B6B" if trend == "rising" else ("#00D2A0" if trend == "falling" else "#6C63FF")

    fig = go.Figure(go.Scatter(
        x=days,
        y=prices,
        mode="lines+markers",
        line=dict(color=color, width=2),
        name="Forecast Price",
        fill="tozeroy",
        fillcolor=f"rgba{tuple(int(color.lstrip('#')[i:i+2], 16) for i in (0,2,4)) + (0.15,)}",
    ))
    current = forecast.get("current_price")
    if current:
        fig.add_hline(y=current, line_dash="dot", line_color="yellow",
                      annotation_text=f"Current: ₹{current:,.0f}")
    fig.update_layout(
        title=title,
        xaxis_title="Days",
        yaxis_title="Price (₹)",
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(17,17,17,0.9)",
        font=dict(family="Inter, sans-serif", color="#e0e0e0"),
    )
    return fig


def platform_distribution_chart(products: List[Dict[str, Any]]) -> go.Figure:
    """Pie chart showing distribution of products by platform."""
    if not products:
        return _empty_chart("No products.")

    platform_counts: Dict[str, int] = {}
    for p in products:
        pl = p.get("platform", "unknown").title()
        platform_counts[pl] = platform_counts.get(pl, 0) + 1

    fig = go.Figure(go.Pie(
        labels=list(platform_counts.keys()),
        values=list(platform_counts.values()),
        hole=0.4,
        marker_colors=px.colors.qualitative.Pastel,
    ))
    fig.update_layout(
        title="Products by Platform",
        template="plotly_dark",
        paper_bgcolor="rgba(17,17,17,0.9)",
        font=dict(family="Inter, sans-serif", color="#e0e0e0"),
    )
    return fig


def _empty_chart(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, xref="paper", yref="paper",
                       x=0.5, y=0.5, showarrow=False, font=dict(size=14))
    fig.update_layout(template="plotly_dark")
    return fig
