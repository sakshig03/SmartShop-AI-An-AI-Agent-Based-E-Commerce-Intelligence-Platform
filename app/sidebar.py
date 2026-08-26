"""
Sidebar
--------
Renders Streamlit sidebar controls.
No business logic here.
"""

import streamlit as st


def render_sidebar() -> dict:
    """
    Render premium sidebar and return user settings.
    """
    with st.sidebar:

        # ── Logo ──────────────────────────────────────────────────────────────
        st.markdown("""
<div style="text-align:center; padding:20px 0 14px;">
    <div style="font-size:38px; line-height:1;">🛍️</div>
    <div style="margin-top:8px; font-size:20px; font-weight:900;
         background: linear-gradient(135deg, #6C63FF, #00D2A0);
         -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
        SmartShop AI
    </div>
    <div style="font-size:9px; color:#334155; letter-spacing:3px; margin-top:3px; text-transform:uppercase;">
        v3.0 Enterprise
    </div>
</div>
""", unsafe_allow_html=True)

        st.divider()

        # ── Platform Selector ─────────────────────────────────────────────────
        st.markdown("""
<div style="font-size:0.68rem; font-weight:700; color:#475569;
     text-transform:uppercase; letter-spacing:0.12em; margin-bottom:8px;">
    ⚙️ Platforms
</div>""", unsafe_allow_html=True)

        platforms = st.multiselect(
            label="Platforms",
            options=["amazon", "flipkart", "ajio", "myntra", "nykaa"],
            default=["amazon", "flipkart"],
            label_visibility="collapsed",
        )

        c1, c2 = st.columns(2)
        with c1:
            show_charts = st.checkbox("📊 Charts",  value=True)
            show_cards  = st.checkbox("🃏 Cards",   value=True)
        with c2:
            show_table  = st.checkbox("📋 Table",   value=False)

        st.divider()

        # ── Quick Queries ─────────────────────────────────────────────────────
        st.markdown("""
<div style="font-size:0.68rem; font-weight:700; color:#475569;
     text-transform:uppercase; letter-spacing:0.12em; margin-bottom:10px;">
    ⚡ Quick Queries
</div>""", unsafe_allow_html=True)

        examples = [
            "Find HP laptop under ₹60,000",
            "Compare Samsung vs Apple mobiles",
            "Best running shoes under ₹3,000 on Myntra",
            "Is the price of iPhone 15 fair?",
            "Show price trend for MacBook",
        ]
        for ex in examples:
            if st.button(ex, use_container_width=True, key=f"ex_{ex[:10]}"):
                st.session_state["quick_query"] = ex

        st.divider()

        # ── Footer ────────────────────────────────────────────────────────────
        st.markdown("""
<div style="text-align:center; font-size:0.7rem; color:#334155; line-height:1.7;">
    ⚡ Powered by LangGraph · Groq<br>
    <span style="color:#6C63FF; font-weight:600;">SmartShop AI v3.0</span>
</div>""", unsafe_allow_html=True)

    return {
        "platforms":   platforms,
        "show_charts": show_charts,
        "show_cards":  show_cards,
        "show_table":  show_table,
    }