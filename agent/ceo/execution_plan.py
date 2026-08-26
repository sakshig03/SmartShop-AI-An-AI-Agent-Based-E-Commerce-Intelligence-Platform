"""
Execution Plan Model
====================

Pydantic model used by the CEO Agent.
LangChain 1.3.9 can directly generate this model using
with_structured_output().
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ExecutionPlan(BaseModel):
    # User Query
    user_query: str = ""

    # Intent
    intent: str = Field(
        description="User intent such as search, compare, review, chart, forecast, fair_price"
    )

    # Product Information
    category: Optional[str] = None
    subcategory: Optional[str] = None
    brand: Optional[str] = None

    # Filters
    budget: Optional[float] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_rating: Optional[float] = None

    # Platforms
    platforms: List[str] = Field(default_factory=list)

    # Tasks
    tasks: List[str] = Field(default_factory=list)

    # Optional Services
    chart_required: bool = False
    review_required: bool = False
    forecast_required: bool = False
    fair_price_required: bool = False
    rag_required: bool = False