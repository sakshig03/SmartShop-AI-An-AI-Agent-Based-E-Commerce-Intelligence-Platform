"""
Visualization Tools Module
--------------------------
Provides helper functions for rendering Plotly charts in Streamlit components.
"""

import plotly.graph_objects as go
import plotly.express as px
from services.chart_service import (
    price_comparison_chart,
    rating_chart,
    platform_distribution_chart,
    _empty_chart
)

def generate_price_trend_chart(product_id: int = 1) -> go.Figure:
    sample_products = [
        {"name": f"Product #{product_id}", "price": 49999, "rating": 4.5},
        {"name": "Competitor A", "price": 54999, "rating": 4.2},
        {"name": "Competitor B", "price": 47999, "rating": 4.0},
    ]
    return price_comparison_chart(sample_products, title=f"Price Comparison for Product #{product_id}")

def generate_platform_comparison_chart(arg_val: str = "") -> go.Figure:
    sample_products = [
        {"name": "Amazon", "price": 49999, "platform": "amazon"},
        {"name": "Flipkart", "price": 48999, "platform": "flipkart"},
        {"name": "Ajio", "price": 51999, "platform": "ajio"},
    ]
    return platform_distribution_chart(sample_products)

def generate_deal_breakdown_chart() -> go.Figure:
    fig = go.Figure(data=[go.Pie(labels=['Fair Deal', 'Good Deal', 'Overpriced'], values=[60, 30, 10], hole=.3)])
    fig.update_layout(template="plotly_dark", title="Deal Quality Breakdown")
    return fig

__all__ = [
    "generate_price_trend_chart",
    "generate_platform_comparison_chart",
    "generate_deal_breakdown_chart"
]
