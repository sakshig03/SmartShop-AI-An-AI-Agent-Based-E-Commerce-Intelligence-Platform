"""
LangGraph Workflow Builder
---------------------------
Wires all real agent nodes into a StateGraph.

Flow:
  START → CEO ──(chitchat?)──► END  (short-circuit)
               └─(normal)───► Supervisor → [Manager (conditional)] → END
"""

from langgraph.graph import StateGraph, START, END

from agent.graph.state import SmartShopState
from agent.graph.conditional_edges import route_from_ceo, route_to_manager

# ── Agent Nodes ───────────────────────────────────────────────────────────────
from agent.ceo.ceo_agent import ceo_node
from agent.supervisor.supervisor import supervisor_node

from agent.managers.electronics_manager import run as electronics_manager_node
from agent.managers.fashion_manager     import run as fashion_manager_node
from agent.managers.beauty_manager      import run as beauty_manager_node
from agent.managers.analytics_manager   import run as analytics_manager_node
from agent.managers.knowledge_manager   import run as knowledge_manager_node


# ─── Build Graph ──────────────────────────────────────────────────────────────

builder = StateGraph(SmartShopState)

# Nodes
builder.add_node("CEO",                 ceo_node)
builder.add_node("Supervisor",          supervisor_node)
builder.add_node("electronics_manager", electronics_manager_node)
builder.add_node("fashion_manager",     fashion_manager_node)
builder.add_node("beauty_manager",      beauty_manager_node)
builder.add_node("analytics_manager",   analytics_manager_node)
builder.add_node("knowledge_manager",   knowledge_manager_node)

# Entry
builder.add_edge(START, "CEO")

# CEO → conditional: chitchat goes straight to END, else Supervisor
builder.add_conditional_edges(
    "CEO",
    route_from_ceo,
    {
        "__end__":   END,
        "Supervisor": "Supervisor",
    },
)

# Conditional edge: Supervisor → correct Manager
builder.add_conditional_edges(
    "Supervisor",
    route_to_manager,
    {
        "electronics_manager": "electronics_manager",
        "fashion_manager":     "fashion_manager",
        "beauty_manager":      "beauty_manager",
        "analytics_manager":   "analytics_manager",
        "knowledge_manager":   "knowledge_manager",
    },
)

# All managers → END
builder.add_edge("electronics_manager", END)
builder.add_edge("fashion_manager",     END)
builder.add_edge("beauty_manager",      END)
builder.add_edge("analytics_manager",   END)
builder.add_edge("knowledge_manager",   END)

graph = builder.compile()