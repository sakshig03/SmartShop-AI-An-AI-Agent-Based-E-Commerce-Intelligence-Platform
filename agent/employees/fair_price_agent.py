"""
Fair Price Agent
----------------
Uses XGBoost to evaluate if a product is fairly priced.
Calls fair_price_service → model.
No LLM here.
"""

from typing import Dict, Any
from services.fair_price_service import estimate_fair_price


def run(
    product_id: str,
    category: str,
    brand: str,
    rating: float,
    review_count: int,
    listed_price: float,
) -> Dict[str, Any]:
    """
    Evaluate if listed price is fair.
    """
    result = estimate_fair_price(
        category=category,
        brand=brand,
        rating=rating,
        review_count=review_count,
        listed_price=listed_price,
    )

    verdict_emoji = {
        "Fair Price": "✅",
        "Good Deal": "🎉",
        "Overpriced": "⚠️",
    }.get(result.get("verdict", ""), "ℹ️")

    md = f"""### 💰 Fair Price Analysis — `{product_id}`

- **Listed Price** : ₹{listed_price:,.0f}
- **Fair Price**   : ₹{result.get('fair_price', 0):,.0f}
- **Verdict**      : {verdict_emoji} **{result.get('verdict', 'Unknown')}**
"""
    if result.get("difference_pct"):
        md += f"- **Difference**   : {result['difference_pct']}%\n"

    result["formatted_output"] = md
    return result
