"""
Flipkart Agent
--------------
Responsible ONLY for Flipkart product search.
Calls flipkart_service → search_service → SQLite.
"""

from typing import Dict, Any, Optional
from services.flipkart_service import search_flipkart
from utils.helpers import format_price, truncate


def run(
    query: str,
    category: Optional[str] = None,
    brand: Optional[str] = None,
    budget: Optional[float] = None,
    limit: int = 5,
) -> Dict[str, Any]:
    products = search_flipkart(
        query=query,
        category=category,
        brand=brand,
        max_price=budget,
        limit=limit,
    )

    if not products:
        return {
            "platform": "flipkart",
            "products": [],
            "found_count": 0,
            "formatted_output": "❌ No products found on **Flipkart** matching your criteria.",
        }

    top = products[0]
    md  = "### 🛒 Flipkart Search Results\n\n"
    md += f"**Top Pick**: **{top['name'][:50]}** — {format_price(top['price'])} ({top['rating']} ⭐)\n\n"
    md += "| # | Product | Price | Rating | Discount |\n"
    md += "|---|---------|-------|--------|----------|\n"
    for i, p in enumerate(products, 1):
        disc = f"{p.get('discount_pct', 0):.0f}% OFF" if p.get("discount_pct") else "—"
        md += f"| {i} | {truncate(p['name'], 40)} | {format_price(p['price'])} | ⭐ {p['rating']} | {disc} |\n"

    return {
        "platform": "flipkart",
        "products": products,
        "found_count": len(products),
        "top_pick": top,
        "formatted_output": md,
    }
