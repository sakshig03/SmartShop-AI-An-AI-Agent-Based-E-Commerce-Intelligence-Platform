"""
Services Layer — Fair Price Service
=====================================
Loads XGBoost model to estimate fair price.
No LLM here.
"""

import os
import numpy as np
from typing import Dict, Any, Optional

from config.settings import XGBOOST_MODEL


def _load_model():
    """Lazy-load the XGBoost model."""
    try:
        import joblib
        return joblib.load(str(XGBOOST_MODEL))
    except Exception as e:
        print(f"[FairPriceService] Could not load XGBoost model: {e}")
        return None


def estimate_fair_price(
    category: str,
    brand: str,
    rating: float,
    review_count: int,
    listed_price: float,
) -> Dict[str, Any]:
    """
    Estimate a fair price using XGBoost.
    Falls back to a heuristic if model unavailable.
    """
    model = _load_model()

    if model is None:
        # Heuristic: deduct up to 15% for low-rated products
        discount = 0.15 * (1 - min(rating / 5.0, 1.0))
        fair_price = round(listed_price * (1 - discount), 2)
        verdict = "Fair" if abs(listed_price - fair_price) / listed_price < 0.08 else "Overpriced"
        return {
            "listed_price": listed_price,
            "fair_price": fair_price,
            "verdict": verdict,
            "model": "heuristic",
        }

    try:
        # Encode category/brand as simple numeric hashes
        cat_code   = abs(hash(category.lower())) % 100
        brand_code = abs(hash(brand.lower())) % 100
        features   = np.array([[cat_code, brand_code, rating, review_count]])
        fair_price = round(float(model.predict(features)[0]), 2)
        diff_pct   = abs(listed_price - fair_price) / max(fair_price, 1) * 100

        if diff_pct <= 8:
            verdict = "Fair Price"
        elif listed_price > fair_price:
            verdict = "Overpriced"
        else:
            verdict = "Good Deal"

        return {
            "listed_price": listed_price,
            "fair_price": fair_price,
            "verdict": verdict,
            "difference_pct": round(diff_pct, 1),
            "model": "xgboost",
        }
    except Exception as e:
        print(f"[FairPriceService] Prediction error: {e}")
        return {
            "listed_price": listed_price,
            "fair_price": listed_price,
            "verdict": "Unknown",
            "model": "error",
        }
