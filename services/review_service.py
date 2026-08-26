"""
Services Layer — Review Service
=================================
Fetches product reviews from SQLite.
Runs basic sentiment analysis.
No LLM here.
"""

import sqlite3
from typing import List, Dict, Any, Optional

from config.settings import DB_PATH


def get_reviews(product_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Fetch reviews for a product from SQLite."""
    sql = """
        SELECT product_id, reviewer_name, review_rating AS rating,
               review_text, review_date, sentiment_label
        FROM reviews
        WHERE product_id = ?
        ORDER BY review_date DESC
        LIMIT ?
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql, (product_id, limit))
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        print(f"[ReviewService] DB error: {e}")
        return []


def summarize_reviews(reviews: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compute a simple sentiment summary from reviews.
    Positive: rating >= 4 | Neutral: 3 | Negative: < 3
    """
    if not reviews:
        return {
            "total": 0,
            "average_rating": None,
            "positive_pct": 0,
            "neutral_pct": 0,
            "negative_pct": 0,
            "summary": "No reviews found.",
        }

    ratings = [r.get("rating", 3) for r in reviews]
    avg = sum(ratings) / len(ratings)
    positive = sum(1 for r in ratings if r >= 4)
    neutral   = sum(1 for r in ratings if r == 3)
    negative  = sum(1 for r in ratings if r < 3)
    total = len(ratings)

    sentiment = "positive" if avg >= 4.0 else ("neutral" if avg >= 3.0 else "negative")
    summary = (
        f"Based on {total} reviews, this product is rated {avg:.1f}/5 ⭐. "
        f"Overall sentiment is **{sentiment}**. "
        f"{positive} positive, {neutral} neutral, {negative} negative reviews."
    )
    return {
        "total": total,
        "average_rating": round(avg, 2),
        "positive_pct": round(positive / total * 100, 1),
        "neutral_pct": round(neutral / total * 100, 1),
        "negative_pct": round(negative / total * 100, 1),
        "summary": summary,
        "sentiment": sentiment,
    }


def get_review_summary(product_id: str) -> Dict[str, Any]:
    """Convenience: fetch + summarize reviews for a product."""
    reviews = get_reviews(product_id)
    stats   = summarize_reviews(reviews)
    stats["reviews"] = reviews
    return stats
