"""
Services Layer — Search Service
================================
Central SQLite product search.
All platform agents call this service.
No LLM here.
"""

import sqlite3
import re
from typing import List, Dict, Any, Optional

from config.settings import DB_PATH

# Conversational filler words to ignore during keyword matching
STOP_WORDS = {
    'i', 'me', 'my', 'we', 'our', 'you', 'your', 'he', 'him', 'his', 'she', 'her',
    'it', 'its', 'they', 'them', 'their', 'what', 'which', 'who', 'this', 'that',
    'am', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had',
    'do', 'does', 'did', 'but', 'if', 'or', 'because', 'as', 'while', 'of',
    'at', 'by', 'for', 'with', 'about', 'into', 'during', 'before', 'after',
    'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under',
    'want', 'buy', 'budget', 'looking', 'look', 'need', 'please', 'can',
    'show', 'give', 'find', 'search', 'get', 'top', 'best', 'good', 'great',
    'cheap', 'expensive', 'deal', 'price', 'brand', 'less', 'than',
    'around', 'within', 'item', 'items', 'a', 'an', 'the',
}

# Specific, targeted category/subcategory aliases (no broad umbrella terms)
CATEGORY_ALIASES = {
    "laptop":          ["laptop", "laptops", "ultrabook", "notebook"],
    "laptops":         ["laptop", "laptops", "ultrabook", "notebook"],
    "mobile":          ["mobile", "mobiles", "smartphone", "smartphones"],
    "mobiles":         ["mobile", "mobiles", "smartphone", "smartphones"],
    "smartphone":      ["mobile", "mobiles", "smartphone", "smartphones"],
    "smartphones":     ["mobile", "mobiles", "smartphone", "smartphones"],
    "phone":           ["mobile", "mobiles", "smartphone", "smartphones"],
    "phones":          ["mobile", "mobiles", "smartphone", "smartphones"],
    "headphone":       ["headphone", "headphones"],
    "headphones":      ["headphone", "headphones"],
    "earphone":        ["earphone", "earphones"],
    "earphones":       ["earphone", "earphones"],
    "speaker":         ["speaker", "speakers"],
    "speakers":        ["speaker", "speakers"],
    "camera":          ["camera", "cameras", "dslr"],
    "smartwatch":      ["smartwatch", "smartwatches", "watch"],
    "tv":              ["television", "televisions", "tv"],
    "television":      ["television", "televisions", "tv"],
    "shirt":           ["shirt", "shirts"],
    "tshirt":          ["tshirt", "tshirts", "t-shirt", "t-shirts"],
    "jeans":           ["jeans", "mens_jeans", "womens_jeans"],
    "shoes":           ["shoes", "sneakers", "mens_shoes", "womens_shoes", "sandals", "footwear"],
    "sneakers":        ["sneakers", "shoes", "mens_shoes", "womens_shoes"],
    "running shoes":   ["sneakers", "shoes", "mens_shoes", "womens_shoes"],
    "footwear":        ["shoes", "sneakers", "sandals", "mens_shoes", "womens_shoes"],
    "kurti":           ["kurti", "kurtis", "kurti_sets", "ethnic_kurta"],
    "kurta":           ["kurti", "kurtis", "ethnic_kurta"],
    "dress":           ["dress", "dresses"],
    "top":             ["top", "tops", "womens_tops"],
    "trousers":        ["trousers"],
    "jacket":          ["jacket", "jackets"],
    "skirt":           ["skirt"],
    "beauty":          ["beauty", "makeup", "skincare"],
    "skincare":        ["skincare", "beauty"],
    "makeup":          ["makeup", "beauty"],
    "lipstick":        ["lipstick"],
    "foundation":      ["foundation"],
    "serum":           ["serum", "serums", "hair_serum"],
    "moisturizer":     ["moisturizer"],
    "shampoo":         ["shampoo"],
    "electronics":     ["electronics"],
    "fashion":         ["fashion", "mens_fashion", "womens_fashion"],
}


def _normalize(word: str) -> str:
    w = word.lower().strip()
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("es") and len(w) > 4 and not w.endswith("ss"):
        return w[:-2]
    if w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
        return w[:-1]
    return w


def _extract_budget(text: str) -> Optional[float]:
    patterns = [
        r'(?:under|below|less\s+than|within|upto|up\s+to|max|budget\s+of?)\s*₹?\s*([\d,]+)',
        r'₹\s*([\d,]+)',
        r'([\d,]+)\s*(?:rs|rupees|inr)',
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return float(m.group(1).replace(",", ""))
    return None


def _category_conditions(category: str) -> tuple:
    """
    Build flexible category/subcategory SQL conditions.
    Maps CEO category names to precise DB values.
    """
    aliases = CATEGORY_ALIASES.get(category.lower(), [category.lower()])
    sub_conds = []
    params = []
    for alias in aliases:
        sub_conds.append("LOWER(category) LIKE ?")
        params.append(f"%{alias}%")
        sub_conds.append("LOWER(subcategory) LIKE ?")
        params.append(f"%{alias}%")
    return f"({' OR '.join(sub_conds)})", params


def search_products(
    query_text: str = "",
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    platform: Optional[str] = None,
    brand: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit: int = 5,
) -> List[Dict[str, Any]]:
    """
    Search products in SQLite database.
    Returns a list of product dicts.
    """
    budget_from_query = _extract_budget(query_text)
    if max_price is None and budget_from_query:
        max_price = budget_from_query

    # Extract alphabetic search keywords (ignore digits like 60000, 30000)
    words = re.findall(r'\b[a-zA-Z]+\b', query_text)
    keywords = [
        _normalize(w) for w in words
        if w.lower() not in STOP_WORDS and len(w) > 1
    ]

    base_conditions: list = []
    base_params: list = []

    # ── Category filtering ──────────────────────────────────────────────────
    if category:
        cat_cond, cat_params = _category_conditions(category)
        base_conditions.append(cat_cond)
        base_params.extend(cat_params)

    # ── Subcategory ─────────────────────────────────────────────────────────
    if subcategory:
        base_conditions.append("LOWER(subcategory) LIKE ?")
        base_params.append(f"%{subcategory.lower()}%")

    # ── Platform ────────────────────────────────────────────────────────────
    if platform:
        base_conditions.append("LOWER(platform) = ?")
        base_params.append(platform.lower())

    # ── Brand ───────────────────────────────────────────────────────────────
    if brand:
        base_conditions.append("LOWER(brand) LIKE ?")
        base_params.append(f"%{brand.lower()}%")

    # ── Price range ─────────────────────────────────────────────────────────
    if min_price is not None:
        base_conditions.append("price >= ?")
        base_params.append(min_price)

    if max_price is not None:
        base_conditions.append("price <= ?")
        base_params.append(max_price)

    conditions = list(base_conditions)
    params = list(base_params)

    # ── Keyword search: name + brand + subcategory ──────────────────────────
    # Exclude keywords if category filter already matches the category word (e.g. 'laptop')
    active_keywords = [
        kw for kw in keywords
        if not (category and _normalize(category) in kw)
    ]

    if active_keywords:
        kw_parts = []
        for kw in active_keywords:
            kw_parts.append(
                "(LOWER(name) LIKE ? OR LOWER(brand) LIKE ? OR LOWER(subcategory) LIKE ?)"
            )
            like = f"%{kw}%"
            params.extend([like, like, like])
        conditions.append(f"({' OR '.join(kw_parts)})")

    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    sql = f"""
        SELECT product_id, name, brand, category, subcategory, platform,
               price, discount_pct, rating, num_reviews
        FROM products
        {where_clause}
        ORDER BY rating DESC, num_reviews DESC
        LIMIT ?
    """
    params.append(limit)

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        conn.close()

        # Fallback search if strict category + keyword condition produced 0 results
        if not rows and active_keywords:
            relaxed_where = "WHERE " + " AND ".join(base_conditions) if base_conditions else ""
            sql_relaxed = f"""
                SELECT product_id, name, brand, category, subcategory, platform,
                       price, discount_pct, rating, num_reviews
                FROM products
                {relaxed_where}
                ORDER BY rating DESC, num_reviews DESC
                LIMIT ?
            """
            conn = sqlite3.connect(str(DB_PATH))
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            relaxed_params = list(base_params) + [limit]
            cur.execute(sql_relaxed, relaxed_params)
            rows = cur.fetchall()
            conn.close()

        return [dict(r) for r in rows]

    except Exception as e:
        print(f"[SearchService] DB error: {e}")
        return []
