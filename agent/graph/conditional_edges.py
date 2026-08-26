"""
Conditional Edges
------------------
Routing functions used by LangGraph conditional edges.
Each function reads state and returns the name of the next node.
"""

from agent.graph.state import SmartShopState


def route_from_ceo(state: SmartShopState) -> str:
    """
    After CEO runs, decide whether to route to Supervisor (normal query)
    or skip directly to END (chitchat / greetings).
    """
    if state.get("is_chitchat", False):
        return "__end__"
    return "Supervisor"


def route_to_manager(state: SmartShopState) -> str:
    """
    After Supervisor sets state['manager'], route to the correct manager node.
    """
    manager = state.get("manager", "electronics_manager")
    valid = {
        "electronics_manager",
        "fashion_manager",
        "beauty_manager",
        "analytics_manager",
        "knowledge_manager",
    }
    return manager if manager in valid else "electronics_manager"
