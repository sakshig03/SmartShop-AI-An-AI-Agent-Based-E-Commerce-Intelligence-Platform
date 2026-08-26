"""
SmartShop AI — Senior Shopping Manager
======================================
Coordinates catalog search across Amazon, Flipkart, Ajio, Myntra, and Nykaa employee agents.
"""

from typing import Dict, Any, Optional, Callable, List
from agent.managers.base_manager import BaseManagerAgent, log_manager_trace
from agent.employees.platform_agents import (
    AmazonAgent,
    FlipkartAgent,
    AjioAgent,
    MyntraAgent,
    NykaaAgent,
)

class ShoppingManager(BaseManagerAgent):
    """
    Coordinates product search and platform comparison requests.
    """
    def __init__(self):
        super().__init__(name="Senior Shopping Manager", department="E-Commerce Shopping")
        self.platform_agents = {
            "amazon": AmazonAgent(),
            "flipkart": FlipkartAgent(),
            "ajio": AjioAgent(),
            "myntra": MyntraAgent(),
            "nykaa": NykaaAgent(),
        }

    def handle_request(self, task_data: Dict[str, Any], trace: Optional[Callable[[str], None]] = None) -> Dict[str, Any]:
        target_platforms: List[str] = task_data.get("platforms", ["amazon", "flipkart"])
        if not target_platforms:
            target_platforms = ["amazon", "flipkart"]

        log_manager_trace(
            trace,
            f"🏢 **Senior Shopping Manager**: Coordinating search across {', '.join(target_platforms).title()} platform agents..."
        )

        results = []
        platform_outputs = []

        for p_name in target_platforms:
            p_clean = p_name.lower()
            if p_clean in self.platform_agents:
                agent_res = self.platform_agents[p_clean].execute(task_data, trace=trace)
                results.append(agent_res)
                if agent_res.get("formatted_output"):
                    platform_outputs.append(agent_res["formatted_output"])

        combined_text = "\n\n---\n\n".join(platform_outputs) if platform_outputs else "No products found across target platforms."

        return {
            "manager": self.name,
            "target_platforms": target_platforms,
            "platform_results": results,
            "formatted_output": combined_text
        }
