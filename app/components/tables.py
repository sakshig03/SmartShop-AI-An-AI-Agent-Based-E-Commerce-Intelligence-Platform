"""
App components — data tables (premium dark theme redesign)
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any
from utils.helpers import format_price


def render_products_table(products: List[Dict[str, Any]]) -> None:
    """Render a formatted premium product comparison table with dark styling."""
    if not products:
        return

    rows = []
    for p in products:
        disc = p.get("discount_pct", 0)
        rows.append({
            "Product":  p.get("name", "")[:50],
            "Platform": p.get("platform", "").title(),
            "Brand":    p.get("brand", "—"),
            "Price":    format_price(p.get("price", 0)),
            "MRP":      format_price(p.get("mrp", 0)) if p.get("mrp") else "—",
            "Discount": f"{disc:.0f}%" if disc else "—",
            "Rating":   f"{p.get('rating', 0)} ⭐",
            "Reviews":  f"{int(p.get('num_reviews', 0)):,}",
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        width="stretch",
        hide_index=True,
        column_config={
            "Product":  st.column_config.TextColumn("🛍️ Product",  width="large"),
            "Platform": st.column_config.TextColumn("🏪 Platform", width="small"),
            "Brand":    st.column_config.TextColumn("🏷️ Brand",    width="small"),
            "Price":    st.column_config.TextColumn("💰 Price",    width="small"),
            "MRP":      st.column_config.TextColumn("📋 MRP",      width="small"),
            "Discount": st.column_config.TextColumn("🏷️ Discount", width="small"),
            "Rating":   st.column_config.TextColumn("⭐ Rating",   width="small"),
            "Reviews":  st.column_config.TextColumn("💬 Reviews",  width="small"),
        },
    )
