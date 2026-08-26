"""
SmartShop AI — Central Configuration
All paths, API keys, model parameters, and platform definitions.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).parent

# Data paths
DATA_DIR = BASE_DIR / "web_scraping" / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
GENERATED_DATA_DIR = DATA_DIR / "generated"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Model paths
MODEL_DIR = BASE_DIR / "models"
FAIR_PRICE_MODEL_PATH = MODEL_DIR / "fair_price" / "fair_price_model.pkl"
GOOD_DEAL_MODEL_PATH = MODEL_DIR / "good_deal" / "good_deal_model.pkl"
LSTM_MODEL_PATH = MODEL_DIR / "price_forecast" / "lstm_model.h5"

# Database
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "smartshop.db"

# Vector store
CHROMA_DIR = BASE_DIR / "embeddings" / "chroma_db"

# ============================================================
# API KEYS
# ============================================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ============================================================
# LLM CONFIGURATION
# ============================================================

# Primary: Groq (fast, free)
# Fallback: Gemini (when Groq rate-limited)
PRIMARY_LLM = "groq"
GROQ_MODEL = "llama-3.1-70b-versatile"
GEMINI_MODEL = "gemini-1.5-flash"

# Temperature for different tasks
LLM_TEMPERATURE_AGENT = 0.1       # Low for tool selection
LLM_TEMPERATURE_CREATIVE = 0.7    # Higher for summaries
LLM_TEMPERATURE_RAG = 0.2         # Low for factual answers

# ============================================================
# EMBEDDING MODEL
# ============================================================

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384

# ============================================================
# DATA GENERATION CONFIG
# ============================================================

TOTAL_PRODUCTS_TARGET = 60000
REVIEWS_PER_PRODUCT_AVG = 3
RANDOM_SEED = 42

# ============================================================
# PLATFORMS & CATEGORIES
# ============================================================

PLATFORMS = {
    "amazon": {
        "display_name": "Amazon",
        "categories": {
            "electronics": ["laptops", "mobiles", "headphones"],
            "home_appliances": ["ac", "microwave_ovens", "refrigerators",
                                "washing_machines", "water_purifiers"],
            "fashion": ["mens_tshirts", "mens_jeans", "mens_shoes",
                        "womens_tops", "womens_jeans", "womens_shoes",
                        "womens_tshirts", "backpacks"],
        }
    },
    "flipkart": {
        "display_name": "Flipkart",
        "categories": {
            "electronics": ["laptops", "mobiles", "headphones"],
            "home_appliances": ["ac", "microwave_ovens", "refrigerators",
                                "washing_machines", "water_purifiers"],
            "fashion": ["mens_tshirts", "mens_jeans", "mens_shoes",
                        "womens_tops", "womens_jeans", "womens_shoes",
                        "womens_tshirts", "backpacks"],
        }
    },
    "ajio": {
        "display_name": "Ajio",
        "categories": {
            "mens_fashion": ["backpacks", "shirts", "sneakers", "tshirts",
                             "sandals", "ethnic_kurta", "trousers", "jeans"],
            "womens_fashion": ["kurti_sets", "trousers", "jeans", "tops",
                               "shirts", "tshirts", "jewellery", "sneakers"],
        }
    },
    "myntra": {
        "display_name": "Myntra",
        "categories": {
            "mens_fashion": ["backpacks", "shirts", "sneakers", "tshirts",
                             "sandals", "ethnic_kurta", "trousers", "jeans"],
            "womens_fashion": ["kurti_sets", "trousers", "jeans", "tops",
                               "shirts", "tshirts", "jewellery", "sneakers"],
        }
    },
    "nykaa": {
        "display_name": "Nykaa",
        "categories": {
            "makeup": ["lipstick", "foundation", "mascara",
                       "eyeshadow_palette", "compact_powder", "blush"],
            "skincare": ["face_wash", "moisturizer", "sunscreen",
                         "serum", "face_mask"],
            "haircare": ["shampoo", "conditioner", "hair_oil", "hair_serum"],
            "bath_and_body": ["body_wash", "body_lotion", "soap"],
            "fragrance": ["perfume_men", "perfume_women",
                          "deodorant", "body_mist"],
        }
    },
}

# ============================================================
# AGENT HIERARCHY
# ============================================================

AGENT_HIERARCHY = {
    "ceo": {
        "name": "CEO Agent",
        "role": "Master Orchestrator",
        "reports_to": None,
        "manages": ["sm_ecommerce", "sm_analytics", "sm_research"],
    },
    "sm_ecommerce": {
        "name": "Senior Manager: E-Commerce",
        "role": "Platform Router",
        "manages": ["jm_amazon", "jm_flipkart", "jm_ajio", "jm_myntra", "jm_nykaa"],
    },
    "sm_analytics": {
        "name": "Senior Manager: Analytics",
        "role": "ML & Visualization",
        "manages": ["jm_ml", "jm_viz", "jm_csv"],
    },
    "sm_research": {
        "name": "Senior Manager: Research",
        "role": "Reviews & Knowledge",
        "manages": ["jm_review", "jm_knowledge", "jm_comparison"],
    },
}

# ============================================================
# STREAMLIT CONFIG
# ============================================================

STREAMLIT_PAGE_TITLE = "SmartShop AI"
STREAMLIT_PAGE_ICON = "🛒"
STREAMLIT_LAYOUT = "wide"

# Ensure directories exist
for dir_path in [RAW_DATA_DIR, GENERATED_DATA_DIR, PROCESSED_DATA_DIR,
                 MODEL_DIR, DB_DIR, CHROMA_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)
