"""
Multi-Agent runner wrapper for SmartShop AI
"""

from agent.graph.supervisor_graph import run_smartshop_graph

def run_multi_agent_system(user_query: str, trace_callback=None) -> str:
    return run_smartshop_graph(user_query, trace_callback=trace_callback)

class CEOAgentWrapper:
    def process_client_request(self, query: str) -> str:
        return run_smartshop_graph(query)

ceo_agent = CEOAgentWrapper()

__all__ = ["run_multi_agent_system", "ceo_agent"]
