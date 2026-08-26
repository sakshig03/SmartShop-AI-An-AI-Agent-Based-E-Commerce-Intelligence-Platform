"""
AJIO — Backpacks Scraper
FIX: Switched to AJIO JSON API to bypass Akamai bot protection ("Access Denied").
     HTML pages are blocked; the JSON API works without restrictions.
TEST MODE: TEST_LIMIT = 5  →  Only 5 products scraped per run.
           To restore full scraping: comment out the `if count > TEST_LIMIT` block.

# ──────────────────────────────────────────────────────────────────────────────
# ORIGINAL HTML SCRAPER CODE (commented out — uncomment to restore)
# ──────────────────────────────────────────────────────────────────────────────
# driver.get("https://www.ajio.com/backpacks/c/830401001")
# ... HTML page blocked by Akamai with "Access Denied"
# ──────────────────────────────────────────────────────────────────────────────
"""

import json
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config import get_output_dir

from selenium import webdriver
import pandas as pd
import time

OUT_DIR = get_output_dir('ajio')

# ── TEST MODE ─────────────────────────────────────────────────────────────────
# Set TEST_LIMIT to control max products per run during testing.
# To restore full scraping: comment out the `if count > TEST_LIMIT: break` line.
TEST_LIMIT = 5
# ─────────────────────────────────────────────────────────────────────────────

# AJIO JSON API — not blocked by Akamai
SEARCH_QUERY = "backpacks"
API_URL = (
    f"https://www.ajio.com/api/search"
    f"?fields=FULL&currentPage=0&pageSize=45&format=json&query={SEARCH_QUERY}"
)

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
driver = webdriver.Chrome(options=options)

product_data = []
review_data = []

def safe_get(d, *keys, default=""):
    """Safely navigate nested dict."""
    for k in keys:
        if isinstance(d, dict):
            d = d.get(k, {})
        else:
            return default
    return d if d else default

def fmt_price(price_obj):
    if isinstance(price_obj, dict):
        return price_obj.get("formattedValue", "") or price_obj.get("value", "")
    return ""

try:
    print(f"Fetching AJIO Search API: {SEARCH_QUERY}")
    driver.get(API_URL)
    time.sleep(3)

    raw = driver.find_element("tag name", "pre").text
    data = json.loads(raw)
    products = data.get("products", [])
    print(f"Products found in API: {len(products)}")

    for count, p in enumerate(products, start=1):
        # ── TEST MODE LIMIT ──────────────────────────────────────────────────
        if count > TEST_LIMIT:
            print(f"  [TEST MODE] Stopping at {TEST_LIMIT} products.")
            break
        # ────────────────────────────────────────────────────────────────────

        product_id = count

        fnl  = p.get("fnlColorVariantData") or {}
        code = fnl.get("code") or p.get("code", "")
        slug = p.get("url") or fnl.get("colorGroupUrl") or ""
        link = "https://www.ajio.com" + slug if slug else ""

        name          = p.get("name", "")
        brand         = p.get("brandName", "") or fnl.get("brandName", "")
        price         = fmt_price(p.get("price"))
        mrp           = fmt_price(p.get("wasPrice") or p.get("mrpPrice"))
        discount      = p.get("discount", "") or ""
        rating        = str(p.get("averageRating", ""))
        no_of_reviews = str(p.get("numberOfReviews", ""))

        # Image
        images = p.get("images") or fnl.get("images") or []
        image  = images[0].get("url", "") if images else ""

        # Product attributes
        colour      = ""
        material    = ""
        capacity    = ""
        no_compartments = ""
        closure     = ""
        water_resistant = ""
        country     = ""

        for attr in (p.get("classifications") or []):
            for feat in (attr.get("features") or []):
                key = (feat.get("name") or "").lower()
                val = ""
                for fv in (feat.get("featureValues") or []):
                    val = fv.get("value", "")
                    break
                if "colour" in key or "color" in key:
                    colour = val
                elif "material" in key or "fabric" in key:
                    material = val
                elif "capacity" in key or "volume" in key:
                    capacity = val
                elif "compartment" in key:
                    no_compartments = val
                elif "closure" in key:
                    closure = val
                elif "water" in key:
                    water_resistant = val
                elif "country" in key:
                    country = val

        # Fallback: fnlColorVariantData attributes
        if not colour:    colour    = fnl.get("colour", "")
        if not material:  material  = fnl.get("material", "") or fnl.get("fabric", "")

        product_data.append({
            "Product_ID": product_id, "Name": name, "Brand": brand,
            "Price": price, "MRP": mrp, "Discount": discount,
            "Rating": rating, "No_of_Reviews": no_of_reviews,
            "Colour": colour, "Material": material, "Capacity": capacity,
            "No_of_Compartments": no_compartments, "Closure": closure,
            "Water_Resistant": water_resistant, "Country_of_Origin": country,
            "Image": image, "Link": link
        })

        # AJIO API does not provide individual review text
        review_data.append({
            "Product_ID": product_id, "Reviewer": "",
            "Review_Rating": rating, "Review_Title": "", "Review_Text": ""
        })

        print(f"  [{count}] {name[:50]} | {brand} | {price}")

finally:
    driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

products_df.to_csv(os.path.join(OUT_DIR, "ajio_backpacks_products.csv"), index=False, encoding="utf-8-sig")
reviews_df.to_csv(os.path.join(OUT_DIR, "ajio_backpacks_reviews.csv"),  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}")
print(f"   Reviews  : {len(reviews_df)}")
print("\nProducts sample:")
print(products_df.head())
