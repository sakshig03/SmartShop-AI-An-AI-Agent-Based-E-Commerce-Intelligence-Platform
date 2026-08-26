"""
Visualization Agent
--------------------
Builds Plotly charts from product search results.
Returns a Plotly Figure — NOT text.
Calls chart_service.
No LLM here.
"""

from typing import Dict, Any, List
from services.chart_service import (
    price_comparison_chart,
    rating_chart,
    platform_distribution_chart,
)


def run(
    products: List[Dict[str, Any]],
    chart_type: str = "price",
) -> Dict[str, Any]:
    """
    Generate a chart from product data.

    chart_type options: 'price', 'rating', 'platform'
    """
    if not products:
        return {
            "chart": None,
            "formatted_output": "❌ No products available to visualise.",
        }

    if chart_type == "rating":
        fig = rating_chart(products, title="Product Ratings Comparison")
    elif chart_type == "platform":
        fig = platform_distribution_chart(products)
    else:
        fig = price_comparison_chart(products, title="Price Comparison")

    return {
        "chart": fig,
        "chart_type": chart_type,
        "product_count": len(products),
        "formatted_output": f"📊 Generated **{chart_type}** chart for {len(products)} products.",
    }
