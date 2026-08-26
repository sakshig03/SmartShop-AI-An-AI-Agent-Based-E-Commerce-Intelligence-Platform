"""
supervisor_graph.py — DEPRECATED
----------------------------------
This file is kept only to prevent IDE import errors.
The supervisor has moved to: agent/supervisor/supervisor.py

DO NOT add logic here.
"""

# ✅ Re-export from the correct location
from agent.supervisor.supervisor import supervisor_node  # noqa: F401
from agent.graph.graph_builder import graph

def run_smartshop_graph(user_query: str, trace_callback=None) -> str:
    initial_state = {
        "user_query": user_query,
        "intent": "",
        "category": None,
        "subcategory": None,
        "brand": None,
        "budget": None,
        "platforms": ["amazon", "flipkart", "ajio", "myntra", "nykaa"],
        "chart_required": False,
        "review_required": False,
        "forecast_required": False,
        "fair_price_required": False,
        "rag_required": False,
        "manager": None,
        "employee_agents": [],
        "search_results": [],
        "review_summary": None,
        "fair_price": None,
        "forecast": None,
        "charts": [],
        "rag_answer": None,
        "final_answer": None,
        "execution_log": [],
        "chat_history": [],    # no prior history for standalone calls
    }

    if trace_callback:
        trace_callback(f"📩 Processing query via LangGraph: '{user_query}'")

    result = graph.invoke(initial_state)

    if trace_callback and "execution_log" in result:
        for log in result["execution_log"]:
            trace_callback(log)

    return result.get("final_answer") or "❌ No answer generated."

__all__ = ["supervisor_node", "run_smartshop_graph"]

