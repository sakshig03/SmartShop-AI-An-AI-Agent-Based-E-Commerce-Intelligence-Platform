"""
Forecast Agent
--------------
Runs LSTM price forecast via forecast_service.
Returns structured forecast dict with Plotly chart.
No LLM here.
"""

from typing import Dict, Any
from services.forecast_service import forecast_price
from services.chart_service import forecast_chart


def run(product_id: str, current_price: float, days: int = 30) -> Dict[str, Any]:
    """
    Run price forecast for a product.
    """
    result = forecast_price(
        product_id=product_id,
        current_price=current_price,
        days=days,
    )

    chart = forecast_chart(result, title=f"Price Forecast — {product_id}")
    result["chart"] = chart

    md = f"""### 📈 Price Forecast

- **Product ID** : `{product_id}`
- **Current Price** : ₹{current_price:,.0f}
- **Trend** : {result['trend'].upper()}
- **Forecast Days** : {days}
- **Recommendation** : {result['recommendation']}
"""
    result["formatted_output"] = md
    return result
