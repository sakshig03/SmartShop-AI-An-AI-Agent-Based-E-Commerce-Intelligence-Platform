"""
Shared LangGraph State
-----------------------
Every node receives state and updates it.
"""

from typing import TypedDict, Optional, List, Dict, Any


class SmartShopState(TypedDict):

    # ── User Input ─────────────────────────────────────────
    user_query: str

    # ── CEO Plan Output ────────────────────────────────────
    intent:      str
    category:    Optional[str]
    subcategory: Optional[str]
    brand:       Optional[str]
    budget:      Optional[float]
    platforms:   List[str]

    # ── CEO Flags (what extra tasks are needed) ─────────────
    chart_required:     bool
    review_required:    bool
    forecast_required:  bool
    fair_price_required: bool
    rag_required:       bool

    # ── Routing ────────────────────────────────────────────
    manager:         Optional[str]
    employee_agents: List[str]

    # ── Results ────────────────────────────────────────────
    search_results: List[Dict[str, Any]]
    review_summary: Optional[str]
    fair_price:     Optional[float]
    forecast:       Optional[Dict[str, Any]]
    charts:         List[Any]
    rag_answer:     Optional[str]

    # ── Final ──────────────────────────────────────────────
    final_answer:   Optional[str]
    execution_log:  List[str]

    # ── Conversation Memory ─────────────────────────────────
    # List of previous turns: [{"role": "user"|"assistant", "content": str}, ...]
    # Carries the last N messages so the CEO can resolve follow-up questions.
    chat_history:   List[Dict[str, str]]

    # ── Chitchat / Non-shopping ─────────────────────────────────────────────────
    is_chitchat:    bool        # CEO sets True for greetings / small talk
    chitchat_reply: Optional[str]  # friendly reply set by CEO

    # ── Live Scraper ──────────────────────────────────────────────────────────────
    live_data_used: bool        # True when products came from live scraped CSVs