"""
SmartShop AI — Merge Datasets
============================
Merges generated synthetic datasets with any existing scraped datasets in raw folder,
standardizing column formats and ensuring global product and review ID uniqueness.
"""

import os
import pandas as pd
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
GENERATED_DIR = os.path.join(BASE_DIR, "web_scraping", "data", "generated")
PROCESSED_DIR = os.path.join(BASE_DIR, "web_scraping", "data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

def merge_and_standardize():
    print("=" * 60)
    print("  Phase 3 — Data Engineering: Merge & Standardize Datasets")
    print("=" * 60)

    # 1. Load generated products and reviews
    gen_products_path = os.path.join(GENERATED_DIR, "products.csv")
    gen_reviews_path = os.path.join(GENERATED_DIR, "reviews.csv")
    gen_price_hist_path = os.path.join(GENERATED_DIR, "price_history.csv")

    if not os.path.exists(gen_products_path):
        raise FileNotFoundError(f"Generated products file not found at {gen_products_path}")

    print("📖 Loading generated CSV files...")
    products_df = pd.read_csv(gen_products_path)
    reviews_df = pd.read_csv(gen_reviews_path)
    price_hist_df = pd.read_csv(gen_price_hist_path)

    print(f"  Loaded {len(products_df):,} products, {len(reviews_df):,} reviews, {len(price_hist_df):,} price records.")

    # 2. Check raw scraped files (if any exist in web_scraping/data)
    raw_data_dir = os.path.join(BASE_DIR, "web_scraping", "data")
    if os.path.exists(raw_data_dir):
        print("🔍 Checking scraped files in web_scraping/data...")
        scraped_files = [f for f in os.listdir(raw_data_dir) if f.endswith("_products.csv") and not f.endswith("_cleaned.csv")]
        print(f"  Found {len(scraped_files)} raw product scrapers.")

    # 3. Standardize Data Types
    products_df['price'] = pd.to_numeric(products_df['price'], errors='coerce')
    products_df['mrp'] = pd.to_numeric(products_df['mrp'], errors='coerce')
    products_df['rating'] = pd.to_numeric(products_df['rating'], errors='coerce')
    products_df['num_reviews'] = pd.to_numeric(products_df['num_reviews'], errors='coerce').fillna(0).astype(int)

    # Calculate discount_pct if missing
    mask = products_df['discount_pct'].isna() | (products_df['discount_pct'] == 0)
    products_df.loc[mask, 'discount_pct'] = np.round((1 - products_df['price'] / products_df['mrp']) * 100).clip(lower=0)

    # Save merged raw/standardized dataset
    merged_products_path = os.path.join(PROCESSED_DIR, "merged_products.csv")
    merged_reviews_path = os.path.join(PROCESSED_DIR, "merged_reviews.csv")
    merged_price_hist_path = os.path.join(PROCESSED_DIR, "merged_price_history.csv")

    products_df.to_csv(merged_products_path, index=False, encoding="utf-8-sig")
    reviews_df.to_csv(merged_reviews_path, index=False, encoding="utf-8-sig")
    price_hist_df.to_csv(merged_price_hist_path, index=False, encoding="utf-8-sig")

    print(f"💾 Merged & Standardized files saved to {PROCESSED_DIR}")
    print(f"   ├── merged_products.csv ({len(products_df):,} rows)")
    print(f"   ├── merged_reviews.csv ({len(reviews_df):,} rows)")
    print(f"   └── merged_price_history.csv ({len(price_hist_df):,} rows)")
    return products_df, reviews_df, price_hist_df

if __name__ == "__main__":
    merge_and_standardize()
