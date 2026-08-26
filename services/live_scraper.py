"""
SmartShop AI — Live Scraper Bridge (v3 — Fixed)
=================================================
Reads real Selenium-scraped CSV data from web_scraping_live/data/ and returns
product dicts with: name, price, brand, rating, image, link, platform.

Fixes:
  - Scans ALL product CSVs across all platforms, not just one
  - Budget/price filter applied when user specifies
  - Brand filter applied when user specifies brand
  - Prefers CSVs with Link column
"""

import os
import re
import glob
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple

# ── Root path to scraped data ─────────────────────────────────────────────────
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA_ROOT    = os.path.join(_PROJECT_ROOT, "web_scraping_live", "data")

# ── Category keyword → (filename_keywords, default_platforms) ────────────────
_CATEGORY_MAP = [
    # Electronics
    (["laptop", "notebook", "computer"],          ["laptop"],    ["amazon", "flipkart"]),
    (["mobile", "phone", "smartphone"],            ["mobile"],    ["amazon", "flipkart"]),
    (["headphone", "earphone", "earbud", "audio"], ["headphone"], ["amazon", "flipkart"]),

    # Home Appliances
    (["air conditioner", "ac "],                   ["AC"],        ["amazon", "flipkart"]),
    (["microwave", "oven"],                         ["microwave"], ["amazon", "flipkart"]),
    (["refrigerator", "fridge"],                    ["refrigerator","refrigerators"], ["amazon","flipkart"]),
    (["washing machine", "washer"],                 ["washing"],   ["amazon", "flipkart"]),
    (["water purifier", "purifier"],                ["water"],     ["amazon", "flipkart"]),

    # Fashion — Mens
    (["mens tshirt","men tshirt","men t-shirt","mens t-shirt",
      "men's tshirt","t-shirt","tshirt","t shirt"],      ["tshirts"], ["myntra","flipkart","amazon","ajio"]),
    (["mens jeans","men jeans","men's jeans","jeans"],   ["jeans"],   ["myntra","flipkart","amazon","ajio"]),
    (["mens shoes","men shoes","men's shoes","men footwear",
      "men sneaker","running shoes"],                    ["shoes"],   ["myntra","flipkart","amazon","ajio"]),

    # Fashion — Womens
    (["womens tshirt","women tshirt","women t-shirt","ladies tshirt"], ["tshirts"], ["myntra","flipkart"]),
    (["womens jeans","women jeans","ladies jeans","women's jeans"],    ["jeans"],   ["myntra","flipkart","amazon","nykaa"]),
    (["womens shoes","women shoes","ladies shoes","women footwear",
      "women sneaker"],                                               ["shoes"],   ["myntra","flipkart","amazon","nykaa"]),
    (["womens tops","women tops","tops","ladies top"],                 ["tops"],    ["amazon","nykaa"]),
    (["backpack","bag","sling bag","rucksack"],                        ["backpack"],["myntra","flipkart","amazon","ajio"]),

    # Beauty / Nykaa
    (["lipstick","lip colour","lip color","lip gloss"],  ["lipstick"], ["nykaa"]),
    (["skincare","moisturizer","serum","face cream","face wash",
      "sunscreen","toner","cleanser"],                  ["skincare"], ["nykaa"]),
    (["makeup","beauty","cosmetics","foundation","mascara"],
                                                        ["lipstick","skincare"], ["nykaa"]),
]


def _detect_category(query: str) -> Optional[Tuple[List[str], List[str]]]:
    """Return (csv_keywords, preferred_platforms) for best match, or None."""
    q = query.lower()
    best_match  = None
    best_length = 0
    for q_keywords, csv_keywords, platforms in _CATEGORY_MAP:
        for kw in q_keywords:
            if kw in q and len(kw) > best_length:
                best_match  = (csv_keywords, platforms)
                best_length = len(kw)
    return best_match


def _extract_budget(query: str) -> Optional[float]:
    """Extract max budget from query. e.g. 'under 60000' → 60000.0"""
    q = query.lower()
    patterns = [
        r'under\s*(?:rs\.?|inr|₹)?\s*([\d,]+)',
        r'below\s*(?:rs\.?|inr|₹)?\s*([\d,]+)',
        r'less\s*than\s*(?:rs\.?|inr|₹)?\s*([\d,]+)',
        r'(?:rs\.?|inr|₹)\s*([\d,]+)',
        r'budget\s*(?:of|is|:)?\s*(?:rs\.?|inr|₹)?\s*([\d,]+)',
        r'([\d,]+)\s*(?:rs|inr|rupees)',
        r'max\s*(?:rs\.?|inr|₹)?\s*([\d,]+)',
    ]
    for pattern in patterns:
        m = re.search(pattern, q)
        if m:
            try:
                return float(m.group(1).replace(",", ""))
            except (ValueError, AttributeError):
                continue
    return None


def _extract_brand(query: str) -> Optional[str]:
    """Detect common brand names in the query."""
    q = query.lower()
    brands = [
        "hp", "dell", "lenovo", "asus", "acer", "apple", "samsung", "mi", "xiaomi",
        "realme", "oneplus", "vivo", "oppo", "motorola", "nokia", "google",
        "boat", "jbl", "sony", "bose", "sennheiser",
        "levis", "lee", "spykar", "wrangler", "pepe jeans", "ucb",
        "nike", "adidas", "puma", "reebok", "campus", "bata", "crocs",
        "lakme", "loreal", "maybelline", "cerave", "minimalist", "dot & key",
        "bewakoof", "h&m", "zara", "us polo", "peter england",
    ]
    for brand in sorted(brands, key=len, reverse=True):
        if brand in q:
            return brand
    return None


def _price_to_float(val) -> float:
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val) if not pd.isna(val) else 0.0
    s = str(val).replace("₹", "").replace(",", "").replace("Rs.", "").replace("INR", "").strip()
    s = re.sub(r"[^\d.]", "", s)
    try:
        return float(s)
    except (ValueError, TypeError):
        return 0.0


def _rating_to_float(val) -> float:
    if val is None:
        return 0.0
    if isinstance(val, float) and pd.isna(val):
        return 0.0
    s = str(val).split("/")[0].strip()
    s = re.sub(r"[^\d.]", "", s)
    try:
        return min(float(s), 5.0)
    except (ValueError, TypeError):
        return 0.0


def _platform_from_path(csv_path: str) -> str:
    p = csv_path.replace("\\", "/").lower()
    for plat in ["amazon", "flipkart", "myntra", "nykaa", "ajio"]:
        if f"/{plat}/" in p:
            return plat
    return "unknown"


def _get_col(row: pd.Series, *keys) -> str:
    """Try multiple column name variants, return first non-null value."""
    for k in keys:
        for v in [k, k.lower(), k.title(), k.upper()]:
            val = row.get(v)
            if val is not None and not (isinstance(val, float) and pd.isna(val)):
                s = str(val).strip()
                if s and s.lower() not in ("nan", "none", ""):
                    return s
    return ""


def _normalize_row(row: pd.Series, platform: str, idx: int) -> Dict[str, Any]:
    name  = _get_col(row, "Name", "name", "Product_Name", "Title", "title", "Product")
    brand = _get_col(row, "Brand", "brand", "Brand_Name", "Manufacturer", "make")
    price = _price_to_float(_get_col(row, "Price", "price", "Selling_Price", "SP", "selling price"))
    mrp   = _price_to_float(_get_col(row, "MRP", "mrp", "Original_Price", "Market_Price", "MP")) or price

    disc_raw = _get_col(row, "Discount", "discount", "Discount_Pct", "Discount%", "disc")
    rating_raw = _get_col(row, "Rating", "rating", "Overall_Rating",
                          "Avg_Rating", "stars", "no.of review")
    reviews  = _get_col(row, "No_of_Reviews", "num_reviews", "Reviews", "Rating_Count",
                        "No_Reviews", "Review_Count", "Ratings", "no_of_review", "no.of review")
    image    = _get_col(row, "Image", "image", "Image_URL", "img_url", "Img", "ImageURL",
                        "Photo", "Thumbnail", "thumbnail")
    link     = _get_col(row, "Link", "link", "URL", "Product_URL", "url", "ProductURL",
                        "Url", "product_link", "Product_Link")

    # ── Myntra CSV quirk: Name = brand, Brand = product description ─────────
    # Detect: if 'Name' looks like a brand (short, no spaces) and 'Brand' is long
    if platform == "myntra" and name and brand:
        if len(name.split()) <= 2 and len(brand.split()) >= 3:
            # Swap them: actual product = brand col, brand = name col
            actual_product = brand
            actual_brand   = name
            name  = actual_brand + " — " + actual_product   # e.g. "Snitch — Black Mid-Rise Relaxed Fit Jeans"
            brand = actual_brand

    # ── Myntra Rating quirk: '4.2|160Ratings' ───────────────────────────────
    if "|" in rating_raw:
        parts = rating_raw.split("|")
        rating_raw = parts[0].strip()
        if not reviews and len(parts) > 1:
            reviews = parts[1].strip()

    rating = _rating_to_float(rating_raw)

    # ── Discount cleanup: '(30% OFF)' ─────────────────────────────────────────
    disc_raw = disc_raw.replace("(", "").replace(")", "").replace("OFF", "").strip()

    # Compute discount pct
    disc_pct = 0.0
    try:
        disc_pct = float(re.sub(r"[^\d.]", "", disc_raw.replace("%", "").strip()))
    except (ValueError, TypeError, AttributeError):
        if mrp and price and mrp > price > 0:
            disc_pct = round((mrp - price) / mrp * 100, 1)

    # Review count
    try:
        num_reviews = int(re.sub(r"[^\d]", "", str(reviews))) if reviews else 0
    except (ValueError, TypeError):
        num_reviews = 0

    return {
        "product_id":   f"live_{platform}_{idx}",
        "name":         name or "Unknown Product",
        "brand":        brand or "N/A",
        "price":        price,
        "mrp":          mrp,
        "discount_pct": disc_pct,
        "rating":       rating,
        "num_reviews":  num_reviews,
        "platform":     platform,
        "image":        image,
        "link":         link,
        "category":     "",
        "source":       "live_scraped",
    }


def _find_matching_csvs(csv_keywords: List[str], preferred_platforms: List[str]) -> List[str]:
    """
    Find all *_products.csv files under _DATA_ROOT whose filename contains
    any of csv_keywords AND whose path contains one of preferred_platforms.
    """
    if not os.path.isdir(_DATA_ROOT):
        return []

    all_csvs = glob.glob(os.path.join(_DATA_ROOT, "**", "*.csv"), recursive=True)
    matched  = []

    for csv_path in all_csvs:
        fname      = os.path.basename(csv_path).lower()
        path_lower = csv_path.replace("\\", "/").lower()

        # Skip review files
        if "review" in fname:
            continue

        # Must belong to a preferred platform
        if not any(f"/{p}/" in path_lower for p in preferred_platforms):
            continue

        # Must match one of the category keywords in filename
        if any(kw.lower() in fname for kw in csv_keywords):
            matched.append(csv_path)

    # Prefer CSVs that likely have Link column (sort by file size desc — larger = more columns)
    matched.sort(key=lambda f: os.path.getsize(f), reverse=True)
    return matched


def get_live_products(
    query: str,
    platforms: List[str] = None,
    max_results: int = 12,
    budget: Optional[float] = None,
    brand: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Main entry. Returns real scraped product dicts with image + link for the query.

    Args:
        query:       User's search query.
        platforms:   Optional list to filter by platform.
        max_results: Max products to return.
        budget:      Auto-extracted from query if not passed.
        brand:       Auto-extracted from query if not passed.
    """
    detection = _detect_category(query)
    if not detection:
        return []

    csv_keywords, preferred_platforms = detection

    # Auto-extract budget and brand from query
    if budget is None:
        budget = _extract_budget(query)
    if brand is None:
        brand = _extract_brand(query)

    # Platform filter
    allowed = [p.lower() for p in platforms] if platforms else preferred_platforms
    filtered_platforms = [p for p in preferred_platforms if p in allowed] or preferred_platforms

    csv_files = _find_matching_csvs(csv_keywords, filtered_platforms)
    if not csv_files:
        return []

    products: List[Dict[str, Any]] = []
    seen_names: set = set()

    for csv_path in csv_files:
        platform = _platform_from_path(csv_path)
        try:
            df = pd.read_csv(csv_path, encoding="utf-8-sig", on_bad_lines="skip")
        except Exception:
            continue

        for idx, row in df.iterrows():
            prod = _normalize_row(row, platform, idx)

            # Skip unknowns
            if prod["name"] == "Unknown Product":
                continue

            # ── Brand filter ────────────────────────────────────────────────
            if brand:
                name_lower  = prod["name"].lower()
                brand_lower = prod["brand"].lower()
                if brand.lower() not in name_lower and brand.lower() not in brand_lower:
                    continue

            # ── Budget filter ───────────────────────────────────────────────
            if budget and prod["price"] > 0:
                if prod["price"] > budget:
                    continue

            # ── Deduplicate by name (first 40 chars) ────────────────────────
            name_key = prod["name"][:40].lower().strip()
            if name_key in seen_names:
                continue
            seen_names.add(name_key)

            products.append(prod)

    # ── Sort: with links first, then with images, then by rating desc ────────
    products.sort(key=lambda p: (
        0 if p.get("link") else 1,
        0 if p.get("image") else 1,
        -p.get("rating", 0),
    ))

    return products[:max_results]


def has_live_data(query: str) -> bool:
    """Quick check: do we have scraped CSV data matching this query?"""
    detection = _detect_category(query)
    if not detection:
        return False
    csv_keywords, preferred_platforms = detection
    return len(_find_matching_csvs(csv_keywords, preferred_platforms)) > 0
