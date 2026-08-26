"""
SmartShop AI — Streamlit E-Commerce Intelligence Chatbot
=========================================================
Entry: streamlit run app/streamlit_app.py

Features:
  ✅ Smart chitchat detection — greetings get polite reply only
  ✅ Live scraped data with images + clickable product links
  ✅ Automatic agent routing (CEO decides — no mode selector)
  ✅ Real-time execution trace sidebar
  ✅ Charts only shown when relevant to query
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
import sys
import streamlit as st

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR   = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from config import STREAMLIT_PAGE_TITLE, STREAMLIT_PAGE_ICON, STREAMLIT_LAYOUT
from agent.graph.graph_builder import graph
from services.live_scraper import get_live_products, has_live_data, _extract_budget, _extract_brand
from app.components.chart_renderer import render_inline_charts
from app.components.cards import render_cards
from app.components.charts import render_charts
from app.components.metrics import render_metrics

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=STREAMLIT_PAGE_TITLE,
    page_icon=STREAMLIT_PAGE_ICON,
    layout=STREAMLIT_LAYOUT,
    initial_sidebar_state="expanded"
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: #050510;
    color: #e2e8f0;
}
.main { background: #050510; }
.block-container { padding: 1.5rem 2rem; max-width: 100%; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0a1f 0%, #050510 100%) !important;
    border-right: 1px solid rgba(108,99,255,0.2) !important;
}
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }

.stChatMessage {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(108,99,255,0.18) !important;
    border-radius: 16px !important;
    margin-bottom: 12px !important;
    backdrop-filter: blur(10px);
    transition: box-shadow 0.3s ease;
}
.stChatMessage:hover { box-shadow: 0 0 20px rgba(108,99,255,0.12) !important; }

.stChatInputContainer {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(108,99,255,0.35) !important;
    border-radius: 14px !important;
}
.stChatInputContainer textarea {
    background: transparent !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
}
.stChatInputContainer textarea::placeholder { color: #475569 !important; }

.stButton > button {
    background: linear-gradient(135deg, rgba(108,99,255,0.2), rgba(0,210,160,0.15)) !important;
    border: 1px solid rgba(108,99,255,0.4) !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, rgba(108,99,255,0.4), rgba(0,210,160,0.3)) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.25) !important;
}

[data-testid="stFileUploader"] {
    background: rgba(108,99,255,0.06) !important;
    border: 1px dashed rgba(108,99,255,0.35) !important;
    border-radius: 12px !important;
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0a0a1f; }
::-webkit-scrollbar-thumb { background: linear-gradient(180deg,#6C63FF,#00D2A0); border-radius:10px; }

hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg,transparent,rgba(108,99,255,0.4),transparent) !important;
    margin: 12px 0 !important;
}

@keyframes shimmer {
    0%   { background-position: -200% center; }
    100% { background-position: 200% center; }
}
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.4; transform: scale(0.8); }
}

.main-title {
    font-size: 2.5rem; font-weight: 900;
    background: linear-gradient(135deg, #6C63FF 0%, #00D2A0 45%, #FF6B6B 100%);
    background-size: 200% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    animation: shimmer 4s linear infinite;
    margin-bottom: 3px; line-height: 1.1;
}
.sub-title {
    color: #64748b; font-size: 0.95rem; margin-bottom: 16px;
}
.platform-badge {
    display: inline-block; padding: 4px 13px; border-radius: 20px;
    color: white; font-weight: 700; font-size: 0.75rem;
    margin-right: 6px; margin-bottom: 5px;
}
.trace-card {
    font-size: 0.76rem; padding: 6px 10px 6px 12px; margin-bottom: 5px;
    background: rgba(255,255,255,0.03); border-radius: 8px;
    border-left: 3px solid #6C63FF; color: #94a3b8;
    font-family: 'Inter', monospace; animation: fadeInUp 0.3s ease;
}
.trace-card.active {
    border-left-color: #00D2A0; color: #00D2A0;
    background: rgba(0,210,160,0.05);
}
.trace-card.error { border-left-color: #FF6B6B; color: #FF6B6B; }
.chitchat-box {
    background: linear-gradient(135deg,rgba(108,99,255,0.1),rgba(0,210,160,0.07));
    border: 1px solid rgba(108,99,255,0.3); border-radius: 16px;
    padding: 16px 20px; font-size: 0.94rem; color: #cbd5e1; line-height: 1.6;
}
.section-label {
    font-size: 0.68rem; font-weight: 700; color: #475569;
    text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "trace_logs" not in st.session_state:
    st.session_state.trace_logs = ["ℹ️ System ready. Waiting for query…"]

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
<div style="text-align:center;padding:18px 0 12px;">
    <div style="font-size:36px;line-height:1;">🛒</div>
    <div style="margin-top:7px;font-size:19px;font-weight:900;
         background:linear-gradient(135deg,#6C63FF,#00D2A0);
         -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;">
        SmartShop AI
    </div>
    <div style="font-size:9px;color:#334155;letter-spacing:3px;margin-top:3px;text-transform:uppercase;">
        Real-Time Intelligence
    </div>
</div>
""", unsafe_allow_html=True)

    st.markdown('<hr>', unsafe_allow_html=True)

    st.markdown('<div class="section-label">⚙️ Filter Platforms</div>', unsafe_allow_html=True)
    platforms = st.multiselect(
        "Platforms", ["amazon","flipkart","ajio","myntra","nykaa"],
        default=["amazon","flipkart","myntra"],
        label_visibility="collapsed"
    )

    c1, c2 = st.columns(2)
    with c1:
        show_charts = st.checkbox("📊 Charts", value=True)
        show_cards  = st.checkbox("🃏 Cards",  value=True)
    with c2:
        show_table = st.checkbox("📋 Table", value=False)

    st.markdown('<hr>', unsafe_allow_html=True)

    st.markdown('<div class="section-label">⚡ Quick Queries</div>', unsafe_allow_html=True)
    for ex in [
        "Find laptop under ₹60,000",
        "Best mens jeans on Myntra",
        "Women shoes under ₹2,000",
        "Compare Samsung vs Apple mobile",
        "Skincare products on Nykaa",
    ]:
        if st.button(ex, use_container_width=True, key=f"q_{ex[:12]}"):
            st.session_state["quick_query"] = ex

    st.markdown('<hr>', unsafe_allow_html=True)

    st.markdown("""
<div style="display:flex;align-items:center;gap:5px;margin-bottom:6px;">
    <div style="width:6px;height:6px;background:#00D2A0;border-radius:50%;
         animation:pulse-dot 1.5s infinite;flex-shrink:0;"></div>
    <span class="section-label" style="margin:0;">Live Trace</span>
</div>""", unsafe_allow_html=True)

    sidebar_trace_placeholder = st.empty()

    def update_sidebar_trace(logs_list):
        html = ""
        for i, log in enumerate(logs_list[-12:]):
            is_last = (i == len(logs_list[-12:]) - 1)
            is_err  = "❌" in log
            cls = "trace-card error" if is_err else ("trace-card active" if is_last else "trace-card")
            html += f'<div class="{cls}">{log}</div>'
        sidebar_trace_placeholder.markdown(html, unsafe_allow_html=True)

    update_sidebar_trace(st.session_state.trace_logs)

    st.markdown('<hr>', unsafe_allow_html=True)
    st.markdown('<div style="text-align:center;font-size:0.68rem;color:#334155;">⚡ LangGraph · Groq · Live Data</div>', unsafe_allow_html=True)

# ── Main Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div style="animation:fadeInUp 0.6s ease;margin-bottom:4px;">
    <div class="main-title">🛒 SmartShop AI</div>
    <div class="sub-title">Real-Time Multi-Agent Intelligence · Amazon · Flipkart · Ajio · Myntra · Nykaa</div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="margin-bottom:18px;">
    <span class="platform-badge" style="background:linear-gradient(135deg,#FF9900,#FF6600);">🟠 Amazon</span>
    <span class="platform-badge" style="background:linear-gradient(135deg,#2874F0,#1a5cc8);">🔵 Flipkart</span>
    <span class="platform-badge" style="background:linear-gradient(135deg,#2C4152,#1a2e3d);">⚫ Ajio</span>
    <span class="platform-badge" style="background:linear-gradient(135deg,#E42529,#b51c1f);">🔴 Myntra</span>
    <span class="platform-badge" style="background:linear-gradient(135deg,#FC2779,#d01762);">🩷 Nykaa</span>
</div>
""", unsafe_allow_html=True)

# Welcome card when no messages
if not st.session_state.messages:
    st.markdown("""
<div class="chitchat-box" style="text-align:center;margin-bottom:16px;">
    <div style="font-size:1.8rem;margin-bottom:6px;">👋</div>
    <b style="color:#e2e8f0;">Welcome to SmartShop AI!</b><br>
    <span style="font-size:0.85rem;color:#94a3b8;">
        Search products with <b style="color:#00D2A0;">real scraped data</b> — images &amp; direct links included.<br>
        Try: <span style="color:#a78bfa;">"Find HP laptop under ₹60,000"</span> or
        <span style="color:#a78bfa;">"Best mens jeans on Myntra"</span>
    </span>
</div>
""", unsafe_allow_html=True)

# ── Chat History ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("is_chitchat"):
            st.markdown(f'<div class="chitchat-box">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            render_inline_charts(msg["content"])
            if msg["role"] == "assistant" and msg.get("state"):
                s = msg["state"]
                if show_cards and s.get("search_results"):
                    render_cards(s["search_results"])
                if show_charts and s.get("charts"):
                    render_charts(s["charts"])

# ── Handle quick-query ────────────────────────────────────────────────────────
pending = st.session_state.pop("quick_query", None)

# ── Chat Input ────────────────────────────────────────────────────────────────
prompt = st.chat_input("💬 Ask SmartShop AI  ·  e.g. 'Compare laptops under ₹60,000 on Amazon and Flipkart'") or pending

if prompt:
    st.session_state.trace_logs = [f"📩 Query: {prompt[:60]}"]
    update_sidebar_trace(st.session_state.trace_logs)

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        # Live data check
        live_products = []
        live_data_used = False

        if has_live_data(prompt):
            st.session_state.trace_logs.append("🌐 Live scraped data found — loading…")
            update_sidebar_trace(st.session_state.trace_logs)
            with st.spinner("🌐 Loading real-time product data…"):
                _budget = _extract_budget(prompt)
                _brand  = _extract_brand(prompt)
                live_products = get_live_products(
                    prompt,
                    platforms=platforms or None,
                    max_results=9,
                    budget=_budget,
                    brand=_brand,
                )
            if live_products:
                live_data_used = True
                count_links = sum(1 for p in live_products if p.get("link"))
                count_imgs  = sum(1 for p in live_products if p.get("image"))
                st.session_state.trace_logs.append(
                    f"  ✅ {len(live_products)} products | {count_links} with links | {count_imgs} with images"
                    + (f" | budget: ₹{_budget:,.0f}" if _budget else "")
                    + (f" | brand: {_brand}" if _brand else "")
                )
            else:
                st.session_state.trace_logs.append("  ℹ️ Using database fallback")
            update_sidebar_trace(st.session_state.trace_logs)

        # Build initial state
        chat_history = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages[-6:]
        ]
        initial_state = {
            "user_query": prompt, "intent": "", "category": None,
            "subcategory": None, "brand": None, "budget": None,
            "platforms": platforms or ["amazon","flipkart","myntra"],
            "chart_required": False, "review_required": False,
            "forecast_required": False, "fair_price_required": False, "rag_required": False,
            "manager": None, "employee_agents": [],
            "search_results": live_products,
            "review_summary": None, "fair_price": None, "forecast": None,
            "charts": [], "rag_answer": None, "final_answer": None,
            "execution_log": [], "chat_history": chat_history,
            "is_chitchat": False, "chitchat_reply": None, "live_data_used": live_data_used,
        }

        result_state = initial_state
        seen_logs = set()
        is_chitchat = False

        with st.spinner("🤖 Agents processing…"):
            try:
                for chunk in graph.stream(initial_state, stream_mode="updates"):
                    for node_name, node_state in chunk.items():
                        merged = dict(result_state)
                        for k, v in node_state.items():
                            if isinstance(v, list) and isinstance(merged.get(k), list) and k != "execution_log":
                                if k == "search_results" and live_data_used and live_products:
                                    existing_ids = {p.get("product_id") for p in merged[k]}
                                    merged[k] = merged[k] + [p for p in v if p.get("product_id") not in existing_ids]
                                else:
                                    merged[k] = merged[k] + v
                            else:
                                merged[k] = v
                        result_state = merged
                        if node_state.get("is_chitchat"):
                            is_chitchat = True
                        for log in node_state.get("execution_log", []):
                            if log not in seen_logs:
                                seen_logs.add(log)
                                st.session_state.trace_logs.append(log)
                        update_sidebar_trace(st.session_state.trace_logs)
            except Exception as e:
                st.error(f"❌ Error: {e}")
                st.session_state.trace_logs.append(f"❌ {e}")
                update_sidebar_trace(st.session_state.trace_logs)

        answer = result_state.get("final_answer", "")

        if is_chitchat or result_state.get("is_chitchat"):
            st.markdown(f'<div class="chitchat-box">{answer}</div>', unsafe_allow_html=True)
            st.session_state.messages.append({
                "role": "assistant", "content": answer or "Ask me about products! 🛒",
                "is_chitchat": True, "state": {}
            })
        else:
            # Source badge
            if live_data_used:
                st.markdown('<span style="background:rgba(0,210,160,0.12);border:1px solid rgba(0,210,160,0.35);color:#00D2A0;padding:3px 10px;border-radius:10px;font-size:0.7rem;font-weight:700;">🌐 Real-Time Data</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span style="background:rgba(108,99,255,0.1);border:1px solid rgba(108,99,255,0.3);color:#a78bfa;padding:3px 10px;border-radius:10px;font-size:0.7rem;font-weight:700;">🗄️ Database</span>', unsafe_allow_html=True)

            if result_state.get("search_results"):
                render_metrics(result_state)

            if answer:
                render_inline_charts(answer)

            if show_cards and result_state.get("search_results"):
                st.markdown('<hr>', unsafe_allow_html=True)
                st.markdown('<div style="font-size:0.95rem;font-weight:700;color:#e2e8f0;margin-bottom:10px;">🃏 Product Cards <span style="font-size:0.7rem;color:#475569;font-weight:400;">(images &amp; direct links)</span></div>', unsafe_allow_html=True)
                render_cards(result_state["search_results"])

            if show_charts and result_state.get("charts"):
                st.markdown('<hr>', unsafe_allow_html=True)
                render_charts(result_state["charts"])

            if result_state.get("rag_answer"):
                st.markdown(f'<div style="background:rgba(108,99,255,0.08);border:1px solid rgba(108,99,255,0.3);border-radius:12px;padding:12px 16px;color:#a78bfa;font-size:0.88rem;margin-top:10px;">📚 <b>Knowledge Base</b>: {result_state["rag_answer"]}</div>', unsafe_allow_html=True)

            st.session_state.messages.append({
                "role": "assistant", "content": answer or "✅ Done.",
                "is_chitchat": False, "state": result_state
            })