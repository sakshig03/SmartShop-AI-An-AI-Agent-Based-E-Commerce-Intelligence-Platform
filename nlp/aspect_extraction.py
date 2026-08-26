"""
SmartShop AI — NLP Phase 6: Aspect Extraction
==============================================
Extracts key aspect sentiments for product reviews:
- Battery, Performance, Display, Camera, Price, Fit, Fabric, Sound, Cooling
Returns structured aspect summary for any product ID.
"""

import os
import sqlite3
import pandas as pd
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")

ASPECT_KEYWORDS = {
    "Battery": ["battery", "charging", "charger", "mah", "backup", "power"],
    "Performance": ["performance", "speed", "lag", "fast", "slow", "processor", "multitasking", "ram"],
    "Display": ["display", "screen", "colors", "brightness", "oled", "ips", "resolution"],
    "Camera": ["camera", "photo", "picture", "selfie", "lens", "video"],
    "Build Quality": ["build", "quality", "material", "durable", "sturdy", "cheap", "plastic"],
    "Price & Value": ["price", "value", "money", "worth", "expensive", "cheap", "cost"],
    "Sound": ["sound", "audio", "speaker", "bass", "volume", "mic", "anc", "noise"],
    "Fit & Comfort": ["fit", "comfort", "comfortable", "size", "wear", "stitching", "soft"],
}

def extract_aspects_for_product(product_id: int) -> dict:
    conn = sqlite3.connect(DB_PATH)
    reviews_df = pd.read_sql_query(
        "SELECT review_text, review_rating, sentiment_score FROM reviews WHERE product_id = ?",
        conn, params=(product_id,)
    )
    conn.close()

    if len(reviews_df) == 0:
        return {"total_reviews": 0, "aspects": {}}

    aspect_summary = {}

    for aspect, keywords in ASPECT_KEYWORDS.items():
        pattern = r'\b(' + '|'.join(keywords) + r')\b'
        matching_reviews = reviews_df[reviews_df['review_text'].str.contains(pattern, case=False, regex=True, na=False)]

        if len(matching_reviews) > 0:
            avg_sentiment = matching_reviews['sentiment_score'].mean()
            avg_rating = matching_reviews['review_rating'].mean()

            if avg_sentiment >= 0.2:
                sentiment_label = "Positive"
            elif avg_sentiment <= -0.1:
                sentiment_label = "Negative"
            else:
                sentiment_label = "Neutral"

            aspect_summary[aspect] = {
                "mention_count": len(matching_reviews),
                "avg_rating": round(avg_rating, 2),
                "sentiment_score": round(avg_sentiment, 2),
                "sentiment_label": sentiment_label
            }

    return {
        "product_id": product_id,
        "total_reviews": len(reviews_df),
        "aspects": aspect_summary
    }

if __name__ == "__main__":
    res = extract_aspects_for_product(1)
    print("Aspect Extraction Test for Product 1:", res)
