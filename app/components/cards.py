"""
SmartShop AI — Product Cards (Streamlit-native + working links)
================================================================
Uses native Streamlit widgets to guarantee correct rendering:
  - st.image()       → product images
  - st.markdown()    → text with standard markdown links (always clickable)
  - No multi-call open/close div pattern (doesn't work in Streamlit)
"""

import streamlit as st
from typing import List, Dict, Any


PLATFORM_CONFIG = {
    "amazon":   {"color": "#FF9900", "emoji": "🟠"},
    "flipkart": {"color": "#2874F0", "emoji": "🔵"},
    "ajio":     {"color": "#2C4152", "emoji": "⚫"},
    "myntra":   {"color": "#E42529", "emoji": "🔴"},
    "nykaa":    {"color": "#FC2779", "emoji": "🩷"},
}
DEFAULT_PLT = {"color": "#6C63FF", "emoji": "🛍️"}


def _safe(val, default=""):
    if val is None:
        return default
    s = str(val).strip()
    return s if s and s.lower() not in ("nan", "none", "") else default


def _fmt_price(val) -> str:
    try:
        p = float(val)
        return f"₹{p:,.0f}" if p > 0 else "N/A"
    except (TypeError, ValueError):
        return "N/A"


def _stars(rating) -> str:
    try:
        r = max(0.0, min(float(rating), 5.0))
        full = int(r)
        return "⭐" * full + "☆" * (5 - full)
    except (TypeError, ValueError):
        return "☆☆☆☆☆"


def render_single_card(product: Dict[str, Any]):
    """
    Renders one product card using only native Streamlit components
    + small, self-contained HTML blocks (no open/close div across calls).
    """
    platform = _safe(product.get("platform"), "unknown").lower()
    cfg      = PLATFORM_CONFIG.get(platform, DEFAULT_PLT)

    name       = _safe(product.get("name"),      "Unknown Product")
    brand      = _safe(product.get("brand"),      "")
    price      = product.get("price", 0) or 0
    mrp        = product.get("mrp",   0) or 0
    disc       = product.get("discount_pct", 0) or 0
    rating     = product.get("rating",   0) or 0
    reviews    = product.get("num_reviews", 0) or 0
    image_url  = _safe(product.get("image"), "")
    link_url   = _safe(product.get("link"),  "")

    # ── Full card as one HTML block (no open/close split) ─────────────────────
    # Image rendered via st.image() outside HTML for guaranteed rendering

    price_str = _fmt_price(price)
    mrp_html  = (
        f'<s style="color:#475569;font-size:0.82rem;margin-left:6px;">{_fmt_price(mrp)}</s>'
        if float(mrp) > float(price) > 0 else ""
    )
    disc_html = (
        f'<span style="background:rgba(0,210,160,0.15);color:#00D2A0;'
        f'font-size:0.72rem;font-weight:700;padding:2px 8px;border-radius:6px;'
        f'border:1px solid rgba(0,210,160,0.3);margin-left:6px;">🏷️ {float(disc):.0f}% OFF</span>'
        if float(disc) > 0 else ""
    )
    stars = _stars(rating)
    try:
        r_disp    = f"{float(rating):.1f}" if float(rating) > 0 else "N/A"
        rev_count = int(reviews) if reviews else 0
    except (TypeError, ValueError):
        r_disp    = "N/A"
        rev_count = 0

    brand_line = f'<div style="font-size:0.74rem;color:#64748b;margin:2px 0 6px;">{brand}</div>' if brand else ""

    st.markdown(f"""
<div style="background:rgba(255,255,255,0.025);border:1px solid {cfg['color']}44;
    border-radius:16px;padding:14px 14px 10px;margin-bottom:4px;
    box-shadow:0 4px 16px {cfg['color']}22;">

  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
    <span style="background:{cfg['color']};color:white;padding:3px 11px;
        border-radius:20px;font-weight:700;font-size:0.7rem;
        text-transform:uppercase;letter-spacing:0.04em;">
      {cfg['emoji']} {platform.title()}
    </span>
    {disc_html}
  </div>

  <div style="font-size:0.88rem;font-weight:700;color:#e2e8f0;
      line-height:1.4;margin-bottom:4px;">{name[:70]}</div>
  {brand_line}

  <div style="display:flex;align-items:baseline;flex-wrap:wrap;margin-bottom:6px;">
    <span style="font-size:1.3rem;font-weight:900;color:#00D2A0;">{price_str}</span>
    {mrp_html}
  </div>

  <div style="font-size:0.78rem;color:#94a3b8;">
    {stars}&nbsp;
    <span style="color:#fbbf24;font-weight:600;">{r_disp}</span>
    &nbsp;·&nbsp;
    <span style="color:#475569;">{rev_count:,} reviews</span>
  </div>
</div>
""", unsafe_allow_html=True)

    # Product image — native st.image (always renders correctly)
    if image_url:
        try:
            st.image(image_url, width="stretch")
        except Exception:
            pass

    # Clickable link — native markdown link (always works in Streamlit)
    if link_url:
        st.markdown(
            f"[🔗 **View on {platform.title()} — Buy Now ↗**]({link_url})",
        )

    st.markdown("---")


def render_cards(products: List[Dict[str, Any]]) -> None:
    """Render up to 6 product cards in a 3-column grid."""
    if not products:
        return

    show = products[:6]
    cols = st.columns(min(len(show), 3))
    for i, product in enumerate(show):
        with cols[i % 3]:
            render_single_card(product)
