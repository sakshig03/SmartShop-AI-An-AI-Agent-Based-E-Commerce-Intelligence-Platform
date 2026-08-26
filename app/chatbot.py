"""
SmartShop AI — Main Chatbot UI (chatbot.py)
=============================================
Entry Point: streamlit run app/chatbot.py

Features:
  ✅ Smart chitchat detection (greetings get polite reply, no product dump)
  ✅ Live scraped data (real product images + clickable links)
  ✅ Fallback to database if no live data found
  ✅ Agent auto-selects via CEO→Supervisor→Manager (no mode selector)
  ✅ Real-time execution trace in sidebar
  ✅ Product cards with image & link
  ✅ Charts shown only when relevant
"""

import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")

import streamlit as st

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SmartShop AI — Real-Time E-Commerce Intelligence",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Premium Global CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: #050510;
    color: #e2e8f0;
}
.main { background: #050510; }
.block-container { padding: 1.2rem 1.8rem; max-width: 100%; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #08081f 0%, #050510 100%) !important;
    border-right: 1px solid rgba(108,99,255,0.18) !important;
}

/* ── Chat Messages ── */
.stChatMessage {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(108,99,255,0.15) !important;
    border-radius: 18px !important;
    margin-bottom: 12px !important;
    backdrop-filter: blur(12px);
    transition: box-shadow 0.3s ease, border-color 0.3s ease;
}
.stChatMessage:hover {
    border-color: rgba(108,99,255,0.35) !important;
    box-shadow: 0 0 25px rgba(108,99,255,0.1) !important;
}

/* ── Chat Input ── */
.stChatInputContainer {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(108,99,255,0.3) !important;
    border-radius: 16px !important;
}
.stChatInputContainer textarea {
    background: transparent !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
}
.stChatInputContainer textarea::placeholder { color: #4a5568 !important; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, rgba(108,99,255,0.15), rgba(0,210,160,0.1)) !important;
    border: 1px solid rgba(108,99,255,0.35) !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, rgba(108,99,255,0.35), rgba(0,210,160,0.25)) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.2) !important;
}

/* ── Checkboxes & Labels ── */
[data-testid="stWidgetLabel"] {
    color: #64748b !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600 !important;
}

/* ── File Uploader ── */
[data-testid="stFileUploader"] {
    background: rgba(108,99,255,0.05) !important;
    border: 1px dashed rgba(108,99,255,0.3) !important;
    border-radius: 12px !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrameResizable"] {
    border: 1px solid rgba(108,99,255,0.2) !important;
    border-radius: 10px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #0a0a20; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #6C63FF, #00D2A0);
    border-radius: 10px;
}

/* ── HR ── */
hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(108,99,255,0.45), transparent) !important;
    margin: 14px 0 !important;
}

/* ── Animations ── */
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
@keyframes spin {
    to { transform: rotate(360deg); }
}

/* ── Trace lines ── */
.trace-line {
    font-size: 0.74rem;
    padding: 4px 0 4px 10px;
    color: #94a3b8;
    border-left: 2px solid rgba(108,99,255,0.35);
    margin: 3px 0;
    font-family: 'Inter', monospace;
    animation: fadeInUp 0.25s ease;
}
.trace-active {
    color: #00D2A0 !important;
    border-left-color: #00D2A0 !important;
    font-weight: 600;
}
.trace-error {
    color: #FF6B6B !important;
    border-left-color: #FF6B6B !important;
}

/* ── Section label ── */
.section-lbl {
    font-size: 0.68rem;
    font-weight: 700;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 8px;
}

/* ── Live badge ── */
.live-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(0,210,160,0.12);
    border: 1px solid rgba(0,210,160,0.35);
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 0.7rem;
    font-weight: 700;
    color: #00D2A0;
    margin-left: 8px;
}
.live-dot {
    width: 6px; height: 6px;
    background: #00D2A0;
    border-radius: 50%;
    animation: pulse-dot 1.5s infinite;
}

/* ── Chitchat reply box ── */
.chitchat-box {
    background: linear-gradient(135deg, rgba(108,99,255,0.1), rgba(0,210,160,0.07));
    border: 1px solid rgba(108,99,255,0.3);
    border-radius: 16px;
    padding: 18px 20px;
    font-size: 0.95rem;
    color: #cbd5e1;
    line-height: 1.6;
}

/* ── Info highlight ── */
.info-box {
    background: rgba(108,99,255,0.08);
    border: 1px solid rgba(108,99,255,0.28);
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 0.88rem;
    color: #a78bfa;
    margin: 10px 0;
}

/* ── Source badge ── */
.source-badge {
    display:inline-block;
    font-size:0.68rem;font-weight:700;
    padding:2px 9px;border-radius:10px;
    margin-bottom:10px;
}
</style>
""", unsafe_allow_html=True)

# ─── Components ────────────────────────────────────────────────────────────────
from app.components.charts  import render_charts
from app.components.cards   import render_cards
from app.components.tables  import render_products_table
from app.components.metrics import render_metrics

# ─── Graph & Live Scraper ──────────────────────────────────────────────────────
from agent.graph.graph_builder import graph
from services.live_scraper import get_live_products, has_live_data, _extract_budget, _extract_brand

# ─── Session State ──────────────────────────────────────────────────────────────
if "messages"      not in st.session_state: st.session_state.messages      = []
if "last_state"    not in st.session_state: st.session_state.last_state    = {}
if "trace_log"     not in st.session_state: st.session_state.trace_log     = []

# ─── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:

    # Logo
    st.markdown("""
<div style="text-align:center; padding:20px 0 14px;">
    <div style="font-size:40px; line-height:1;">🛍️</div>
    <div style="margin-top:8px; font-size:21px; font-weight:900;
         background: linear-gradient(135deg, #6C63FF, #00D2A0);
         -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
        SmartShop AI
    </div>
    <div style="font-size:9px; color:#334155; letter-spacing:3px; margin-top:3px; text-transform:uppercase;">
        Real-Time Intelligence Platform
    </div>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # Platform selector
    st.markdown('<div class="section-lbl">⚙️ Filter Platforms</div>', unsafe_allow_html=True)
    platforms = st.multiselect(
        label="platforms",
        options=["amazon", "flipkart", "ajio", "myntra", "nykaa"],
        default=["amazon", "flipkart", "myntra"],
        label_visibility="collapsed",
    )

    c1, c2 = st.columns(2)
    with c1:
        show_charts = st.checkbox("📊 Charts",  value=True)
        show_cards  = st.checkbox("🃏 Cards",   value=True)
    with c2:
        show_table  = st.checkbox("📋 Table",   value=False)

    st.divider()

    # Quick Queries
    st.markdown('<div class="section-lbl">⚡ Quick Queries</div>', unsafe_allow_html=True)
    examples = [
        "Find laptop under ₹60,000",
        "Compare Samsung vs Apple mobiles",
        "Best mens jeans on Myntra",
        "Women shoes under ₹2,000",
        "Is the price of iPhone 15 fair?",
        "Show me skincare products on Nykaa",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=f"qk_{ex[:14]}"):
            st.session_state["quick_query"] = ex

    st.divider()

    # Execution Trace
    st.markdown("""
<div style="display:flex;align-items:center;gap:6px;margin-bottom:6px;">
    <div style="width:6px;height:6px;background:#00D2A0;border-radius:50%;
         animation:pulse-dot 1.5s infinite;flex-shrink:0;"></div>
    <span class="section-lbl" style="margin:0;">Live Execution Trace</span>
</div>""", unsafe_allow_html=True)

    trace_placeholder = st.empty()

    def render_trace(log_lines, active=False):
        if not log_lines:
            trace_placeholder.markdown(
                '<div style="color:#334155;font-size:0.74rem;font-style:italic;padding:4px 0 0 8px;">Waiting for query…</div>',
                unsafe_allow_html=True,
            )
            return
        html = ""
        for i, line in enumerate(log_lines[-16:]):
            is_last  = active and (i == len(log_lines[-16:]) - 1)
            is_error = "❌" in line
            cls = "trace-error" if is_error else ("trace-active" if is_last else "trace-line")
            html += f'<div class="{cls}">{line}</div>'
        trace_placeholder.markdown(html, unsafe_allow_html=True)

    render_trace(st.session_state.trace_log)

    st.divider()
    st.markdown("""
<div style="text-align:center; font-size:0.7rem; color:#334155; line-height:1.7;">
    🌐 Live data from scraped CSVs<br>
    ⚡ LangGraph · Groq · ChromaDB<br>
    <span style="color:#6C63FF; font-weight:600;">SmartShop AI v3.0</span>
</div>""", unsafe_allow_html=True)

# ─── Main Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:22px 0 8px; animation: fadeInUp 0.6s ease;">
    <h1 style="font-size:2.6rem; font-weight:900; margin:0;
        background: linear-gradient(135deg, #6C63FF 0%, #00D2A0 45%, #FF6B6B 100%);
        background-size: 200% auto;
        -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
        animation: shimmer 4s linear infinite;">
        🛍️ SmartShop AI
    </h1>
    <p style="color:#475569; font-size:0.9rem; margin:5px 0 0; letter-spacing:0.02em;">
        Real-Time Multi-Agent E-Commerce Intelligence
    </p>
    <div style="margin-top:10px; display:flex; justify-content:center; gap:7px; flex-wrap:wrap;">
        <span style="background:linear-gradient(135deg,#FF9900,#FF6600);color:white;padding:3px 11px;border-radius:20px;font-size:0.72rem;font-weight:700;">🟠 Amazon</span>
        <span style="background:linear-gradient(135deg,#2874F0,#1a5cc8);color:white;padding:3px 11px;border-radius:20px;font-size:0.72rem;font-weight:700;">🔵 Flipkart</span>
        <span style="background:linear-gradient(135deg,#2C4152,#1a2e3d);color:white;padding:3px 11px;border-radius:20px;font-size:0.72rem;font-weight:700;">⚫ Ajio</span>
        <span style="background:linear-gradient(135deg,#E42529,#b51c1f);color:white;padding:3px 11px;border-radius:20px;font-size:0.72rem;font-weight:700;">🔴 Myntra</span>
        <span style="background:linear-gradient(135deg,#FC2779,#d01762);color:white;padding:3px 11px;border-radius:20px;font-size:0.72rem;font-weight:700;">🩷 Nykaa</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)

# ─── Welcome message if no history ────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown("""
<div class="chitchat-box" style="text-align:center;margin:8px 0 18px;">
    <div style="font-size:2rem;margin-bottom:8px;">👋</div>
    <div style="font-size:1.05rem;font-weight:700;color:#e2e8f0;margin-bottom:6px;">Welcome to SmartShop AI!</div>
    <div style="font-size:0.88rem;color:#94a3b8;">
        I can search, compare and analyse products across Amazon, Flipkart, Myntra, Nykaa & Ajio
        using <b style="color:#00D2A0;">real scraped data</b> with live images and direct product links.<br><br>
        Try: <span style="color:#a78bfa;">"Find HP laptop under ₹60,000"</span> or
        <span style="color:#a78bfa;">"Best mens jeans on Myntra"</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Helper: handle quick-query button ────────────────────────────────────────
if "quick_query" in st.session_state and st.session_state["quick_query"]:
    st.session_state["_pending_query"] = st.session_state.pop("quick_query")

# ─── Chat History ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        # Chitchat / conversational reply
        if msg.get("is_chitchat"):
            st.markdown(f'<div class="chitchat-box">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("state"):
                s = msg["state"]
                if show_cards and s.get("search_results"):
                    render_cards(s["search_results"])
                if show_table and s.get("search_results"):
                    render_products_table(s["search_results"])
                if show_charts and s.get("charts"):
                    render_charts(s["charts"])

# ─── Chat Input ────────────────────────────────────────────────────────────────
pending = st.session_state.pop("_pending_query", None)
user_input = st.chat_input("💬 Ask SmartShop AI  ·  e.g. 'Find HP laptop under ₹60,000' or 'Best mens jeans on Myntra'") or pending

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.trace_log = [f"📩 Query: {user_input[:60]}"]
    render_trace(st.session_state.trace_log, active=True)

    with st.chat_message("assistant"):

        # ── Step 1: Check for live scraped data ──────────────────────────────
        live_products = []
        live_data_used = False

        if has_live_data(user_input):
            st.session_state.trace_log.append("🌐 Live scraped data found — loading products with images & links…")
            render_trace(st.session_state.trace_log, active=True)

            with st.spinner("🌐 Fetching real-time scraped product data…"):
                _budget = _extract_budget(user_input)
                _brand  = _extract_brand(user_input)
                live_products = get_live_products(
                    user_input,
                    platforms=platforms or None,
                    max_results=9,
                    budget=_budget,
                    brand=_brand,
                )

            if live_products:
                live_data_used = True
                count_with_img  = sum(1 for p in live_products if p.get("image"))
                count_with_link = sum(1 for p in live_products if p.get("link"))
                st.session_state.trace_log.append(
                    f"  ✅ {len(live_products)} live products "
                    f"({count_with_img} with images, {count_with_link} with links)"
                    + (f" | budget ₹{_budget:,.0f}" if _budget else "")
                    + (f" | brand: {_brand}" if _brand else "")
                )
            else:
                st.session_state.trace_log.append("  ℹ️ No live data match — using database fallback")
            render_trace(st.session_state.trace_log, active=True)

        # ── Step 2: Run LangGraph ─────────────────────────────────────────────
        answer_placeholder = st.empty()
        answer_placeholder.markdown("""
<div style="display:flex;align-items:center;gap:8px;color:#6C63FF;font-size:0.9rem;padding:4px 0;">
    <div style="width:8px;height:8px;background:#6C63FF;border-radius:50%;
         animation:pulse-dot 1s infinite;flex-shrink:0;"></div>
    Agents processing your query…
</div>""", unsafe_allow_html=True)

        MAX_HISTORY = 6
        chat_history = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages[-MAX_HISTORY:]
        ]

        initial_state = {
            "user_query":          user_input,
            "intent":              "",
            "category":            None,
            "subcategory":         None,
            "brand":               None,
            "budget":              None,
            "platforms":           platforms or ["amazon", "flipkart", "myntra"],
            "chart_required":      False,
            "review_required":     False,
            "forecast_required":   False,
            "fair_price_required": False,
            "rag_required":        False,
            "manager":             None,
            "employee_agents":     [],
            # Pre-fill search_results with live scraped data if available
            "search_results":      live_products,
            "review_summary":      None,
            "fair_price":          None,
            "forecast":            None,
            "charts":              [],
            "rag_answer":          None,
            "final_answer":        None,
            "execution_log":       [],
            "chat_history":        chat_history,
            # New fields
            "is_chitchat":         False,
            "chitchat_reply":      None,
            "live_data_used":      live_data_used,
        }

        result_state = initial_state
        seen_logs = set()
        is_chitchat = False

        try:
            for chunk in graph.stream(initial_state, stream_mode="updates"):
                for node_name, node_state in chunk.items():
                    # Merge partial state
                    merged = dict(result_state)
                    for k, v in node_state.items():
                        if isinstance(v, list) and isinstance(merged.get(k), list) and k != "execution_log":
                            # Don't duplicate live products already in search_results
                            if k == "search_results" and live_data_used and live_products:
                                # Keep live data; only add DB results not already present
                                existing_ids = {p.get("product_id") for p in merged[k]}
                                new_items = [p for p in v if p.get("product_id") not in existing_ids]
                                merged[k] = merged[k] + new_items
                            else:
                                merged[k] = merged[k] + v
                        else:
                            merged[k] = v
                    result_state = merged

                    # Check for chitchat flag
                    if node_state.get("is_chitchat"):
                        is_chitchat = True

                    # Stream trace logs
                    for log in node_state.get("execution_log", []):
                        if log not in seen_logs:
                            seen_logs.add(log)
                            st.session_state.trace_log.append(log)
                    render_trace(st.session_state.trace_log, active=True)

            answer_placeholder.empty()

        except Exception as e:
            answer_placeholder.error(f"❌ Error: {e}")
            st.session_state.trace_log.append(f"❌ Error: {e}")
            render_trace(st.session_state.trace_log)

        # ── Step 3: Render output ─────────────────────────────────────────────
        answer = result_state.get("final_answer", "")

        if is_chitchat or result_state.get("is_chitchat"):
            # ── Chitchat: just show the reply, no product data ────────────────
            st.markdown(f'<div class="chitchat-box">{answer}</div>', unsafe_allow_html=True)
            st.session_state.messages.append({
                "role":       "assistant",
                "content":    answer or "I'm SmartShop AI! Ask me anything about products. 🛒",
                "is_chitchat": True,
                "state":      {},
            })

        else:
            # ── E-commerce query: show full results ───────────────────────────

            # Live data source badge
            if live_data_used:
                st.markdown("""
<span class="source-badge" style="background:rgba(0,210,160,0.12);
     border:1px solid rgba(0,210,160,0.35);color:#00D2A0;">
    <span style="display:inline-block;width:5px;height:5px;background:#00D2A0;
         border-radius:50%;margin-right:4px;animation:pulse-dot 1.5s infinite;"></span>
    🌐 Real-Time Data
</span>""", unsafe_allow_html=True)
            else:
                st.markdown("""
<span class="source-badge" style="background:rgba(108,99,255,0.1);
     border:1px solid rgba(108,99,255,0.3);color:#a78bfa;">
    🗄️ Database
</span>""", unsafe_allow_html=True)

            # Metric cards (only for product queries)
            if result_state.get("search_results"):
                render_metrics(result_state)

            # Main answer text
            if answer:
                st.markdown(answer)

            # Product cards with images + links
            if show_cards and result_state.get("search_results"):
                st.markdown('<hr>', unsafe_allow_html=True)
                st.markdown("""
<div style="font-size:1rem;font-weight:700;color:#e2e8f0;margin-bottom:12px;">
    🃏 Product Cards
    <span style="font-size:0.72rem;color:#475569;font-weight:400;margin-left:6px;">
        (with images &amp; direct links)
    </span>
</div>""", unsafe_allow_html=True)
                render_cards(result_state["search_results"])

            # Table view
            if show_table and result_state.get("search_results"):
                st.markdown('<hr>', unsafe_allow_html=True)
                st.markdown("""
<div style="font-size:1rem;font-weight:700;color:#e2e8f0;margin-bottom:10px;">📋 Comparison Table</div>
""", unsafe_allow_html=True)
                render_products_table(result_state["search_results"])

            # Charts (only when CEO set chart_required or analytics was run)
            if show_charts and result_state.get("charts"):
                st.markdown('<hr>', unsafe_allow_html=True)
                st.markdown("""
<div style="font-size:1rem;font-weight:700;color:#e2e8f0;margin-bottom:10px;">📊 Analytics & Charts</div>
""", unsafe_allow_html=True)
                render_charts(result_state["charts"])

            # RAG / knowledge base answer
            if result_state.get("rag_answer"):
                st.markdown(f"""
<div class="info-box">
    📚 <b>Knowledge Base</b>: {result_state['rag_answer']}
</div>""", unsafe_allow_html=True)

            # Fair price
            if result_state.get("fair_price"):
                from utils.helpers import format_price
                st.markdown(f"""
<div class="info-box" style="border-color:rgba(0,210,160,0.4);color:#00D2A0;">
    🎯 <b>Fair Price Estimate</b>: {format_price(result_state['fair_price'])}
</div>""", unsafe_allow_html=True)

            st.session_state.messages.append({
                "role":       "assistant",
                "content":    answer or "✅ Request processed.",
                "is_chitchat": False,
                "state":      result_state,
            })

        render_trace(st.session_state.trace_log, active=False)
        st.session_state.last_state = result_state