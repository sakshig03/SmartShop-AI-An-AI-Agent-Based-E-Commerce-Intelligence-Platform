"""
Review Agent
------------
Fetches product reviews and computes sentiment.
Uses review_service → SQLite.
No LLM here.
"""

from typing import Dict, Any, Optional
from services.review_service import get_review_summary


def run(product_id: str) -> Dict[str, Any]:
    """
    Fetch reviews and return a sentiment summary dict.
    """
    result = get_review_summary(product_id)

    md = f"""### 💬 Review Summary for `{product_id}`

- **Total Reviews** : {result['total']}
- **Average Rating** : {result.get('average_rating', 'N/A')} ⭐
- **Positive** : {result['positive_pct']}%
- **Neutral**  : {result['neutral_pct']}%
- **Negative** : {result['negative_pct']}%

> {result['summary']}
"""
    result["formatted_output"] = md
    return result
