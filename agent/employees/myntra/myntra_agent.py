"""
Myntra Agent
------------
Responsible ONLY for Myntra fashion product search.
"""

from typing import Dict, Any, Optional
from services.search_service import search_products
from utils.helpers import format_price, truncate


def run(
    query: str,
    category: Optional[str] = None,
    brand: Optional[str] = None,
    budget: Optional[float] = None,
    limit: int = 5,
) -> Dict[str, Any]:
    products = search_products(
        query_text=query,
        category=category,
        brand=brand,
        platform="myntra",
        max_price=budget,
        limit=limit,
    )

    if not products:
        return {
            "platform": "myntra",
            "products": [],
            "found_count": 0,
            "formatted_output": "❌ No products found on **Myntra** matching your criteria.",
        }

    top = products[0]
    md  = "### 👗 Myntra Search Results\n\n"
    md += f"**Top Pick**: **{top['name'][:50]}** — {format_price(top['price'])} ({top['rating']} ⭐)\n\n"
    md += "| # | Product | Price | Rating | Discount |\n"
    md += "|---|---------|-------|--------|----------|\n"
    for i, p in enumerate(products, 1):
        disc = f"{p.get('discount_pct', 0):.0f}% OFF" if p.get("discount_pct") else "—"
        md += f"| {i} | {truncate(p['name'], 40)} | {format_price(p['price'])} | ⭐ {p['rating']} | {disc} |\n"

    return {
        "platform": "myntra",
        "products": products,
        "found_count": len(products),
        "top_pick": top,
        "formatted_output": md,
    }
