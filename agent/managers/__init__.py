# managers package
from agent.managers import (
    electronics_manager,
    fashion_manager,
    beauty_manager,
    analytics_manager,
    knowledge_manager,
)

MANAGER_MAP = {
    "electronics_manager": electronics_manager,
    "fashion_manager":     fashion_manager,
    "beauty_manager":      beauty_manager,
    "analytics_manager":   analytics_manager,
    "knowledge_manager":   knowledge_manager,
}

__all__ = ["MANAGER_MAP"]
