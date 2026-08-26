"""
CEO Agent
---------
Responsible for:
1. Understanding the user's query.
2. Creating a structured execution plan.
3. Updating the LangGraph state.
"""

import os

from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from agent.ceo.output_models import CEOPlan
from agent.ceo.prompt import CEO_SYSTEM_PROMPT, CEO_CONTEXT_PROMPT
from agent.graph.state import SmartShopState

load_dotenv()


# -------------------------------------------------------
# Select LLM
# -------------------------------------------------------

def get_llm():
    """
    Use Groq if available, otherwise Gemini.
    """

    groq_key = os.getenv("GROQ_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    if groq_key:
        return ChatGroq(
            model="openai/gpt-oss-120b",
            api_key=groq_key,
            temperature=0
        )

    if gemini_key:
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=gemini_key,
            temperature=0
        )

    raise ValueError("No LLM API key found.")


llm = get_llm()

structured_llm = llm.with_structured_output(CEOPlan)


prompt = ChatPromptTemplate.from_messages(
    [
        ("system", CEO_SYSTEM_PROMPT),
        # Human message includes optional chat_history + the current query.
        # {chat_history} is a pre-formatted string; empty string when no history.
        ("human", CEO_CONTEXT_PROMPT)
    ]
)

planner_chain = prompt | structured_llm


# -------------------------------------------------------
# Helper — format conversation history for the prompt
# -------------------------------------------------------

MAX_HISTORY_TURNS = 3   # keep last 3 Q&A pairs (6 messages total)

def _format_history(chat_history: list) -> str:
    """
    Convert chat_history list of {role, content} dicts into a readable
    string the CEO can use to resolve follow-up references.
    Returns empty string when there is no history.
    """
    if not chat_history:
        return ""

    # Trim to last MAX_HISTORY_TURNS * 2 messages
    recent = chat_history[-(MAX_HISTORY_TURNS * 2):]

    lines = ["--- Conversation History (most recent first) ---"]
    for msg in recent:
        role = "User" if msg.get("role") == "user" else "Assistant"
        # Truncate very long assistant answers so we don't blow the token limit
        content = msg.get("content", "")
        if role == "Assistant" and len(content) > 400:
            content = content[:400] + "…"
        lines.append(f"{role}: {content}")
    lines.append("--- End of History ---")
    return "\n".join(lines)


# -------------------------------------------------------
# LangGraph Node
# -------------------------------------------------------

def ceo_node(state: SmartShopState):

    state["execution_log"].append("👑 CEO analysing user request...")

    # Build conversation history string for the prompt
    history_str = _format_history(state.get("chat_history", []))
    if history_str:
        state["execution_log"].append(
            f"🧠 Memory: {len(state.get('chat_history', []))} previous message(s) loaded"
        )

    plan = planner_chain.invoke(
        {
            "chat_history": history_str,
            "query": state["user_query"],
        }
    )

    # ── Chitchat short-circuit ──────────────────────────────────────────────────
    if getattr(plan, "is_chitchat", False):
        state["is_chitchat"]    = True
        state["chitchat_reply"] = (
            plan.chitchat_reply
            or "Hey there! 👋 I'm SmartShop AI, your e-commerce assistant. "
               "Try asking: 'Find HP laptop under ₹60,000' or 'Best running shoes on Myntra'!"
        )
        state["final_answer"]  = state["chitchat_reply"]
        state["execution_log"].append("💬 Chitchat detected — responding directly, no product search.")
        return state

    # ── Normal e-commerce query ─────────────────────────────────────────────────
    state["is_chitchat"]    = False
    state["chitchat_reply"] = None

    state["intent"]      = plan.intent
    state["category"]    = plan.category
    state["subcategory"] = plan.subcategory
    state["brand"]       = plan.brand
    state["budget"]      = plan.budget
    state["platforms"]   = [p.lower() for p in (plan.platforms or ["amazon", "flipkart"])]

    state["chart_required"]      = plan.chart_required
    state["review_required"]     = plan.review_required
    state["forecast_required"]   = plan.forecast_required
    state["fair_price_required"] = plan.fair_price_required
    state["rag_required"]        = plan.rag_required

    state["execution_log"].append(f"📋 Intent    : {plan.intent}")
    state["execution_log"].append(f"🏷  Category  : {plan.category}")
    state["execution_log"].append(f"💰 Budget    : {plan.budget}")
    state["execution_log"].append(f"🛒 Platforms : {state['platforms']}")

    flags = []
    if plan.chart_required:      flags.append("📊 chart")
    if plan.review_required:     flags.append("💬 review")
    if plan.forecast_required:   flags.append("📈 forecast")
    if plan.fair_price_required: flags.append("💰 fair_price")
    if plan.rag_required:        flags.append("📚 rag")
    if flags:
        state["execution_log"].append(f"🔧 Extras    : {', '.join(flags)}")

    return state