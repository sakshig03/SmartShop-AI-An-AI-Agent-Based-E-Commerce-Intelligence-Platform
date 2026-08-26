"""
AJIO — Mens Jeans Scraper
FIX: Switched to AJIO JSON API to bypass Akamai bot protection ("Access Denied").
TEST MODE: TEST_LIMIT = 5  →  Only 5 products scraped per run.
           To restore full scraping: comment out the `if count > TEST_LIMIT: break` line.

# ORIGINAL HTML SCRAPER CODE (blocked by Akamai — do not use)
# driver.get("https://www.ajio.com/mens-jeans/c/830202005") → Access Denied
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
TEST_LIMIT = 5   # Comment out the break below to restore full scraping
# ─────────────────────────────────────────────────────────────────────────────

SEARCH_QUERY = "mens jeans"
API_URL = (
    f"https://www.ajio.com/api/search"
    f"?fields=FULL&currentPage=0&pageSize=45&format=json&query=mens-jeans"
)

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
driver = webdriver.Chrome(options=options)

product_data = []
review_data = []

def fmt_price(price_obj):
    if isinstance(price_obj, dict):
        return price_obj.get("formattedValue", "") or str(price_obj.get("value", ""))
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
        if count > TEST_LIMIT:
            print(f"  [TEST MODE] Stopping at {TEST_LIMIT} products.")
            break

        product_id = count
        fnl  = p.get("fnlColorVariantData") or {}
        slug = p.get("url") or fnl.get("colorGroupUrl") or ""
        link = "https://www.ajio.com" + slug if slug else ""

        name          = p.get("name", "")
        brand         = p.get("brandName", "") or fnl.get("brandName", "")
        price         = fmt_price(p.get("price"))
        mrp           = fmt_price(p.get("wasPrice") or p.get("mrpPrice"))
        discount      = str(p.get("discount", ""))
        rating        = str(p.get("averageRating", ""))
        no_of_reviews = str(p.get("numberOfReviews", ""))

        images = p.get("images") or fnl.get("images") or []
        image  = images[0].get("url", "") if images else ""

        colour  = fnl.get("colour", "")
        fabric  = fnl.get("fabric", "") or fnl.get("material", "")
        fit     = ""
        pattern = ""
        country = ""

        for attr in (p.get("classifications") or []):
            for feat in (attr.get("features") or []):
                key = (feat.get("name") or "").lower()
                val = ""
                for fv in (feat.get("featureValues") or []):
                    val = fv.get("value", "")
                    break
                if "colour" in key or "color" in key:
                    colour = colour or val
                elif "fabric" in key or "material" in key:
                    fabric = fabric or val
                elif "fit" in key:
                    fit = val
                elif "pattern" in key:
                    pattern = val
                elif "country" in key:
                    country = val

        product_data.append({
            "Product_ID": product_id, "Name": name, "Brand": brand,
            "Price": price, "MRP": mrp, "Discount": discount,
            "Rating": rating, "No_of_Reviews": no_of_reviews,
            "Colour": colour, "Fabric": fabric, "Fit": fit,
            "Pattern": pattern, "Country_of_Origin": country,
            "Image": image, "Link": link
        })

        review_data.append({
            "Product_ID": product_id, "Reviewer": "",
            "Review_Rating": rating, "Review_Title": "", "Review_Text": ""
        })

        print(f"  [{count}] {name[:50]} | {brand} | {price}")

finally:
    driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

products_df.to_csv(os.path.join(OUT_DIR, "ajio_mens_jeans_products.csv"), index=False, encoding="utf-8-sig")
reviews_df.to_csv(os.path.join(OUT_DIR, "ajio_mens_jeans_reviews.csv"),  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}")
print(f"   Reviews  : {len(reviews_df)}")
print("\nProducts sample:")
print(products_df.head())
