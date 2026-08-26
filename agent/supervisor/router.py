"""
Supervisor Router
-----------------
Pure routing logic — maps category to manager name.
No LLM. No DB. Just routing rules.
"""

from typing import Optional

ELECTRONICS_KEYWORDS = {
    "laptop", "laptops", "notebook", "ultrabook",
    "mobile", "mobiles", "smartphone", "phone", "phones",
    "tv", "television", "monitor",
    "electronics", "tablet", "ipad",
    "home appliances", "appliance", "refrigerator", "washing machine",
    "camera", "headphone", "speaker", "earphone",
}

FASHION_KEYWORDS = {
    "shirt", "tshirt", "t-shirt", "jeans", "trousers", "pants",
    "kurti", "saree", "dress", "skirt", "jacket", "hoodie",
    "sneakers", "shoes", "footwear", "sandals", "boots",
    "fashion", "clothing", "apparel", "accessories", "bag", "handbag",
    "watch", "belt", "wallet",
}

BEAUTY_KEYWORDS = {
    "beauty", "makeup", "skincare", "haircare", "cosmetics",
    "lipstick", "foundation", "serum", "moisturizer", "shampoo",
    "conditioner", "perfume", "lotion", "sunscreen", "nykaa",
}

ANALYTICS_KEYWORDS = {
    "trend", "forecast", "price trend", "analytics",
    "chart", "graph", "compare prices", "statistics", "analysis",
}

KNOWLEDGE_KEYWORDS = {
    "what is", "tell me about", "explain", "how to", "guide",
    "specification", "difference between", "rag", "knowledge",
}


def route(
    category: Optional[str],
    intent: Optional[str],
    user_query: str = "",
) -> str:
    """
    Determine which manager should handle this request.

    Priority order:
        1. Beauty   — cosmetics / skincare are very specific, check first
        2. Fashion  — clothing / footwear
        3. Electronics — default for physical tech products
        4. Analytics — only when EXPLICITLY asking for charts/trends
        5. Knowledge — general Q&A / RAG fallback (last resort)

    Returns one of:
        'electronics_manager'
        'fashion_manager'
        'beauty_manager'
        'analytics_manager'
        'knowledge_manager'
    """
    text = f"{category or ''} {intent or ''} {user_query}".lower()

    # 0. Intent-based fast path — when CEO explicitly classifies the intent,
    #    honour it directly before keyword scanning.
    if intent in ("forecast", "chart", "analytics"):
        return "analytics_manager"
    if intent == "rag":
        return "knowledge_manager"

    # 1. Beauty first (very domain-specific keywords)
    if any(kw in text for kw in BEAUTY_KEYWORDS):
        return "beauty_manager"

    # 2. Fashion
    if any(kw in text for kw in FASHION_KEYWORDS):
        return "fashion_manager"

    # 3. Electronics (catches laptops, mobiles, etc. before generic fallbacks)
    if any(kw in text for kw in ELECTRONICS_KEYWORDS):
        return "electronics_manager"

    # 4. Analytics — only when user explicitly asks for charts/forecasts
    if any(kw in text for kw in ANALYTICS_KEYWORDS):
        return "analytics_manager"

    # 5. Knowledge — general knowledge / RAG questions
    if any(kw in text for kw in KNOWLEDGE_KEYWORDS):
        return "knowledge_manager"

    # Default: electronics covers most ambiguous product queries
    return "electronics_manager"
