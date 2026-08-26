"""
Services Layer — Forecast Service
====================================
Loads the LSTM price-forecast model and runs prediction.
No LLM here.
"""

import os
import numpy as np
from typing import Dict, Any, Optional

from config.settings import LSTM_MODEL


def _load_model():
    """Lazy-load the LSTM model to avoid segfaults at import time."""
    os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
    try:
        from tensorflow import keras  # noqa: F401
        model = keras.models.load_model(str(LSTM_MODEL))
        return model
    except Exception as e:
        print(f"[ForecastService] Could not load LSTM model: {e}")
        return None


def forecast_price(
    product_id: str,
    current_price: float,
    days: int = 30,
) -> Dict[str, Any]:
    """
    Predict price trend for the next `days` days.
    Falls back to a linear projection if model is unavailable.
    """
    model = _load_model()

    if model is None:
        # Fallback: simple linear trend (±2 % monthly drift)
        future_prices = [
            round(current_price * (1 - 0.002 * i), 2)
            for i in range(days)
        ]
        return {
            "product_id": product_id,
            "current_price": current_price,
            "forecast_prices": future_prices,
            "forecast_days": days,
            "trend": "stable",
            "recommendation": "Price appears stable. Good time to buy.",
            "model": "linear_fallback",
        }

    # Real LSTM prediction
    try:
        seq = np.array([[current_price]] * 10, dtype=np.float32).reshape(1, 10, 1)
        predictions = []
        for _ in range(days):
            pred = model.predict(seq, verbose=0)[0][0]
            predictions.append(round(float(pred), 2))
            seq = np.roll(seq, -1, axis=1)
            seq[0, -1, 0] = pred

        trend = "falling" if predictions[-1] < current_price else "rising"
        rec = (
            "Price is expected to fall. Wait if possible."
            if trend == "falling"
            else "Price is expected to rise. Buy now!"
        )
        return {
            "product_id": product_id,
            "current_price": current_price,
            "forecast_prices": predictions,
            "forecast_days": days,
            "trend": trend,
            "recommendation": rec,
            "model": "lstm",
        }
    except Exception as e:
        print(f"[ForecastService] Prediction error: {e}")
        return {
            "product_id": product_id,
            "current_price": current_price,
            "forecast_prices": [],
            "forecast_days": days,
            "trend": "unknown",
            "recommendation": "Could not generate forecast.",
            "model": "error",
        }
