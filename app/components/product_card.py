"""
SmartShop AI — Single Product Card (Streamlit-native)
Same rendering approach as cards.py — single HTML block + st.image + markdown link.
"""

import streamlit as st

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


def render_product_card(product: dict):
    platform = _safe(product.get("platform"), "amazon").lower()
    cfg      = PLATFORM_CONFIG.get(platform, DEFAULT_PLT)

    name      = _safe(product.get("name"),  "Unknown Product")
    brand     = _safe(product.get("brand"), "")
    price     = product.get("price", 0) or 0
    mrp       = product.get("mrp",   0) or 0
    disc      = product.get("discount_pct", 0) or 0
    rating    = product.get("rating", 0) or 0
    reviews   = product.get("num_reviews", 0) or 0
    image_url = _safe(product.get("image"), "")
    link_url  = _safe(product.get("link"),  "")

    price_str = _fmt_price(price)
    mrp_html  = (
        f'<s style="color:#475569;font-size:0.82rem;margin-left:6px;">{_fmt_price(mrp)}</s>'
        if float(mrp) > float(price) > 0 else ""
    )
    disc_html = (
        f'<span style="background:rgba(0,210,160,0.15);color:#00D2A0;font-size:0.72rem;'
        f'font-weight:700;padding:2px 8px;border-radius:6px;margin-left:6px;">'
        f'🏷️ {float(disc):.0f}% OFF</span>'
        if float(disc) > 0 else ""
    )

    try:
        r_str     = f"{float(rating):.1f}" if float(rating) > 0 else "N/A"
        stars     = "⭐" * min(int(float(rating)), 5) + "☆" * (5 - min(int(float(rating)), 5))
        rev_count = int(reviews) if reviews else 0
    except (TypeError, ValueError):
        r_str = "N/A"; stars = "☆☆☆☆☆"; rev_count = 0

    brand_row = f'<div style="font-size:0.74rem;color:#64748b;margin:2px 0 6px;">{brand}</div>' if brand else ""

    st.markdown(f"""
<div style="background:rgba(255,255,255,0.025);border:1px solid {cfg['color']}44;
    border-radius:16px;padding:14px;margin-bottom:4px;
    box-shadow:0 4px 16px {cfg['color']}22;">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
    <span style="background:{cfg['color']};color:white;padding:3px 11px;border-radius:20px;
        font-weight:700;font-size:0.7rem;text-transform:uppercase;">{cfg['emoji']} {platform.title()}</span>
    {disc_html}
  </div>
  <div style="font-size:0.88rem;font-weight:700;color:#e2e8f0;line-height:1.4;margin-bottom:4px;">{name[:70]}</div>
  {brand_row}
  <div style="margin-bottom:6px;">
    <span style="font-size:1.3rem;font-weight:900;color:#00D2A0;">{price_str}</span> {mrp_html}
  </div>
  <div style="font-size:0.78rem;color:#94a3b8;">{stars} <b style="color:#fbbf24;">{r_str}</b> · {rev_count:,} reviews</div>
</div>
""", unsafe_allow_html=True)

    if image_url:
        try:
            st.image(image_url, width="stretch")
        except Exception:
            pass

    if link_url:
        st.markdown(f"[🔗 **View on {platform.title()} ↗**]({link_url})")

    st.markdown("---")


def render_product_grid(products: list):
    if not products:
        return
    cols = st.columns(min(len(products), 3))
    for i, p in enumerate(products[:6]):
        with cols[i % 3]:
            render_product_card(p)
