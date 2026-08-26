"""
SmartShop AI — Shared Utilities
"""

from typing import Optional


def format_price(price) -> str:
    """Format a number as Indian rupee string."""
    try:
        return f"₹{float(price):,.0f}"
    except (TypeError, ValueError):
        return "N/A"


def truncate(text: str, max_len: int = 40) -> str:
    """Truncate a string to max_len characters."""
    if not text:
        return ""
    return text if len(text) <= max_len else text[:max_len - 1] + "…"


def safe_float(value, default: float = 0.0) -> float:
    """Convert a value to float safely."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def log(msg: str, category: str = "INFO") -> None:
    """Simple console logger with category prefix."""
    prefix = {
        "INFO":    "ℹ️",
        "SUCCESS": "✅",
        "WARNING": "⚠️",
        "ERROR":   "❌",
        "AGENT":   "🤖",
    }.get(category, "•")
    print(f"{prefix}  {msg}")
