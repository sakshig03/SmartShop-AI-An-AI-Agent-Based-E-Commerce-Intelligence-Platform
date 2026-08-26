"""
Knowledge Manager
-----------------
Coordinates: RAG Agent.
No direct DB access. No LLM here.
"""

from typing import Dict, Any
from agent.employees import rag_agent


def run(state: Dict[str, Any]) -> Dict[str, Any]:
    state["execution_log"].append("🏢 Knowledge Manager is coordinating RAG agent...")

    query = state.get("user_query", "")
    result = rag_agent.run(query)

    state["rag_answer"] = result.get("answer", "")
    state["final_answer"] = result["formatted_output"]
    state["execution_log"].append("✅ Knowledge Manager done.")
    return state
