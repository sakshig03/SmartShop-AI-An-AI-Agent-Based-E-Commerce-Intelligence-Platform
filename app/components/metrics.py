"""
App components — metric cards (premium dark glassmorphism redesign)
"""

import streamlit as st
from typing import Dict, Any
from utils.helpers import format_price


def render_metrics(state: Dict[str, Any]) -> None:
    """Render premium quick-glance metric cards from agent state."""
    products  = state.get("search_results", [])
    if not products:
        return

    prices    = [p.get("price", 0)  for p in products if p.get("price")]
    ratings   = [p.get("rating", 0) for p in products if p.get("rating")]
    platforms = len({p.get("platform") for p in products})

    min_price = format_price(min(prices)) if prices else "N/A"
    max_price = format_price(max(prices)) if prices else "N/A"
    avg_rating = f"{sum(ratings)/len(ratings):.1f}" if ratings else "N/A"

    metrics = [
        ("🛍️", "Products Found",  str(len(products)),  "#6C63FF", "rgba(108,99,255,0.15)"),
        ("💰", "Min Price",       min_price,            "#00D2A0", "rgba(0,210,160,0.12)"),
        ("💸", "Max Price",       max_price,            "#FF6B6B", "rgba(255,107,107,0.12)"),
        ("⭐", "Avg Rating",      f"{avg_rating} / 5",  "#fbbf24", "rgba(251,191,36,0.12)"),
        ("🏪", "Platforms",       str(platforms),       "#a78bfa", "rgba(167,139,250,0.12)"),
    ]

    if state.get("fair_price"):
        metrics.append(("🎯", "Fair Price Est.", format_price(state["fair_price"]), "#00D2A0", "rgba(0,210,160,0.12)"))

    # Build custom HTML metric cards
    cols = st.columns(len(metrics))
    for col, (icon, label, value, color, bg) in zip(cols, metrics):
        with col:
            st.markdown(f"""
<div style="
    background: {bg};
    border: 1px solid {color.replace(')', ', 0.35)').replace('rgb', 'rgba') if 'rgba' not in color else color};
    border-radius: 14px;
    padding: 16px 14px;
    text-align: center;
    margin-bottom: 6px;
    transition: all 0.25s ease;
">
    <div style="font-size:1.5rem; line-height:1; margin-bottom:6px;">{icon}</div>
    <div style="font-size:1.2rem; font-weight:900; color:{color}; line-height:1.2;">{value}</div>
    <div style="font-size:0.68rem; color:#475569; font-weight:600;
                text-transform:uppercase; letter-spacing:0.1em; margin-top:5px;">{label}</div>
</div>
""", unsafe_allow_html=True)
