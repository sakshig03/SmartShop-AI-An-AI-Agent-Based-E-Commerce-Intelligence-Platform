"""
Supervisor Agent — LangGraph Node
-----------------------------------
Responsible for:
  1. Reading the CEO's execution plan from state.
  2. Using router.py to decide which manager handles the request.
  3. Setting state["manager"] and state["employee_agents"].
No LLM here.
"""

from agent.graph.state import SmartShopState
from agent.supervisor.router import route


def supervisor_node(state: SmartShopState) -> SmartShopState:

    state["execution_log"].append("👔 Supervisor analysing CEO plan...")

    manager = route(
        category=state.get("category"),
        intent=state.get("intent"),
        user_query=state.get("user_query", ""),
    )

    state["manager"] = manager

    # Decide which employee agents to activate based on platforms + CEO flags
    platforms = [p.lower() for p in (state.get("platforms") or [])]
    employee_agents = list(platforms)  # base: platform agents (all lowercase)

    if state.get("review_required"):
        employee_agents.append("review_agent")
    if state.get("fair_price_required"):
        employee_agents.append("fair_price_agent")
    if state.get("forecast_required"):
        employee_agents.append("forecast_agent")
    if state.get("chart_required") or state.get("forecast_required"):
        employee_agents.append("visualization_agent")
    if state.get("rag_required"):
        employee_agents.append("rag_agent")

    state["employee_agents"] = employee_agents

    state["execution_log"].append(
        f"✅ Supervisor selected → {manager.replace('_', ' ').title()}"
    )
    state["execution_log"].append(
        f"🤖 Active employees → {employee_agents}"
    )

    return state
