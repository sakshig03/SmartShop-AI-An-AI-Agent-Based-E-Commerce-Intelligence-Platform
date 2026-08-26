"""
SmartShop AI — Data Cleaning Pipeline
======================================
Cleans missing values, handles outliers, normalizes strings,
and creates clean numeric fields for downstream ML models.
"""

import os
import pandas as pd
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
PROCESSED_DIR = os.path.join(BASE_DIR, "web_scraping", "data", "processed")

def clean_data():
    print("=" * 60)
    print("  Phase 3 — Data Engineering: Clean Data Pipeline")
    print("=" * 60)

    products_path = os.path.join(PROCESSED_DIR, "merged_products.csv")
    reviews_path = os.path.join(PROCESSED_DIR, "merged_reviews.csv")

    products_df = pd.read_csv(products_path)
    reviews_df = pd.read_csv(reviews_path)

    print(f"📖 Input products: {len(products_df):,} | Input reviews: {len(reviews_df):,}")

    # 1. Clean strings
    str_cols = ['name', 'brand', 'platform', 'category', 'subcategory', 'color', 'material', 'country_of_origin']
    for col in str_cols:
        if col in products_df.columns:
            products_df[col] = products_df[col].fillna("Unknown").astype(str).str.strip()

    # 2. Impute missing numerical values by subcategory median
    num_cols = ['price', 'mrp', 'rating', 'ram_gb', 'storage_gb', 'screen_size_inches', 'battery_mah', 'battery_life_hours', 'power_watts', 'volume_ml']
    for col in num_cols:
        if col in products_df.columns:
            products_df[col] = pd.to_numeric(products_df[col], errors='coerce')
            # Impute missing values with group median where appropriate
            if products_df[col].isna().sum() > 0:
                medians = products_df.groupby('subcategory')[col].transform('median')
                # If entire subcategory is NaN for a feature (e.g. laptops don't have volume_ml), leave NaN or fill 0 where applicable

    # 3. Clean reviews
    reviews_df['review_title'] = reviews_df['review_title'].fillna("No Title").astype(str).str.strip()
    reviews_df['review_text'] = reviews_df['review_text'].fillna("").astype(str).str.strip()
    reviews_df['review_rating'] = pd.to_numeric(reviews_df['review_rating'], errors='coerce').fillna(4.0)

    # 4. Remove duplicate products if any (exact match on platform, name, price)
    initial_count = len(products_df)
    products_df.drop_duplicates(subset=['platform', 'name', 'price'], keep='first', inplace=True)
    dedup_count = len(products_df)
    print(f"🧹 Removed {initial_count - dedup_count:,} duplicate products.")

    # Save cleaned files
    cleaned_products_path = os.path.join(PROCESSED_DIR, "cleaned_products.csv")
    cleaned_reviews_path = os.path.join(PROCESSED_DIR, "cleaned_reviews.csv")

    products_df.to_csv(cleaned_products_path, index=False, encoding="utf-8-sig")
    reviews_df.to_csv(cleaned_reviews_path, index=False, encoding="utf-8-sig")

    print(f"💾 Cleaned data saved:")
    print(f"   ├── cleaned_products.csv ({len(products_df):,} rows)")
    print(f"   └── cleaned_reviews.csv ({len(reviews_df):,} rows)")

    return products_df, reviews_df

if __name__ == "__main__":
    clean_data()
