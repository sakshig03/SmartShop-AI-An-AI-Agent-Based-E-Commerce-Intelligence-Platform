"""
Services Layer — Flipkart Service
===================================
Flipkart-specific queries. Calls search_service.
No LLM here.
"""

from typing import List, Dict, Any, Optional
from services.search_service import search_products


def search_flipkart(
    query: str,
    category: Optional[str] = None,
    brand: Optional[str] = None,
    max_price: Optional[float] = None,
    limit: int = 5,
) -> List[Dict[str, Any]]:
    """Search Flipkart products from SQLite."""
    return search_products(
        query_text=query,
        category=category,
        brand=brand,
        platform="flipkart",
        max_price=max_price,
        limit=limit,
    )
