"""
SmartShop AI — Central Configuration
=====================================
All paths, model names, and settings live here.
Import from here everywhere else.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ─── Paths ────────────────────────────────────────────────
BASE_DIR         = Path(__file__).resolve().parent.parent
DATABASE_DIR     = BASE_DIR / "database"
MODELS_DIR       = BASE_DIR / "models"
SYNTHETIC_DIR    = BASE_DIR / "synthetic_data"

DB_PATH          = DATABASE_DIR / "smartshop.db"

XGBOOST_MODEL    = MODELS_DIR / "fair_price" / "fair_price_model.pkl"
LSTM_MODEL       = MODELS_DIR / "price_forecast" / "price_forecast_model.keras"
SENTIMENT_MODEL  = MODELS_DIR / "sentiment"

# ─── LLM ──────────────────────────────────────────────────
GROQ_API_KEY    = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY  = os.getenv("GEMINI_API_KEY", "")
GROQ_MODEL      = "openai/gpt-oss-120b"
GEMINI_MODEL    = "gemini-1.5-flash"

# ─── Platforms ────────────────────────────────────────────
PLATFORMS = ["amazon", "flipkart", "ajio", "myntra", "nykaa"]

ELECTRONICS_PLATFORMS = ["amazon", "flipkart"]
FASHION_PLATFORMS     = ["ajio", "myntra"]
BEAUTY_PLATFORMS      = ["nykaa"]

# ─── Search ───────────────────────────────────────────────
DEFAULT_SEARCH_LIMIT  = 5
MAX_SEARCH_LIMIT      = 20

# ─── ChromaDB ─────────────────────────────────────────────
CHROMA_DIR        = BASE_DIR / "embeddings"
CHROMA_COLLECTION = "smartshop_products"
