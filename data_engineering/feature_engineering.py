"""
SmartShop AI — Feature Engineering Pipeline
============================================
Creates derived features for ML models (Fair Price XGBoost, Good Deal Classifier):
- price_per_gb_ram, price_per_gb_storage, price_per_inch_screen
- value_score (combination of discount, rating, price ratio)
- deal_quality_label: Good Deal (1), Average (0), Overpriced (-1)
"""

import os
import pandas as pd
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
PROCESSED_DIR = os.path.join(BASE_DIR, "web_scraping", "data", "processed")

def feature_engineering():
    print("=" * 60)
    print("  Phase 3 — Data Engineering: Feature Engineering")
    print("=" * 60)

    products_path = os.path.join(PROCESSED_DIR, "cleaned_products.csv")
    products_df = pd.read_csv(products_path)

    # 1. Derived Ratios
    products_df['price_per_gb_ram'] = np.where(products_df['ram_gb'] > 0, products_df['price'] / products_df['ram_gb'], np.nan)
    products_df['price_per_gb_storage'] = np.where(products_df['storage_gb'] > 0, products_df['price'] / products_df['storage_gb'], np.nan)
    products_df['price_per_inch_screen'] = np.where(products_df['screen_size_inches'] > 0, products_df['price'] / products_df['screen_size_inches'], np.nan)

    # 2. Category Average Price Ratio (price relative to subcategory mean price)
    subcat_mean_price = products_df.groupby('subcategory')['price'].transform('mean')
    subcat_std_price = products_df.groupby('subcategory')['price'].transform('std').replace(0, 1).fillna(1)

    products_df['price_zscore'] = (products_df['price'] - subcat_mean_price) / subcat_std_price
    products_df['price_to_subcat_mean_ratio'] = products_df['price'] / subcat_mean_price

    # 3. Value Score & Good Deal Labeling
    # Good Deal Rule: high rating (>= 4.0), good discount (>= 15%), price below subcategory mean or fair
    # Overpriced Rule: rating < 3.5 or price > 1.3 * subcat_mean with low discount
    # Average: everything else

    discount = products_df['discount_pct'].fillna(0)
    rating = products_df['rating'].fillna(3.5)
    zscore = products_df['price_zscore'].fillna(0)

    conditions = [
        (discount >= 20) & (rating >= 4.0) & (zscore <= 0.5),  # Good Deal
        (discount >= 35) & (rating >= 3.5),                     # Good Deal
        (discount < 10) & (zscore > 1.0) & (rating < 4.0),     # Overpriced
        (rating < 3.2) & (zscore > 0.3),                       # Overpriced
    ]
    choices = ['Good Deal', 'Good Deal', 'Overpriced', 'Overpriced']
    products_df['deal_category'] = np.select(conditions, choices, default='Average')

    # Numerical label for classification model
    label_map = {'Good Deal': 2, 'Average': 1, 'Overpriced': 0}
    products_df['deal_label'] = products_df['deal_category'].map(label_map)

    # 4. Save Final Engineered Dataset
    final_path = os.path.join(PROCESSED_DIR, "featured_products.csv")
    products_df.to_csv(final_path, index=False, encoding="utf-8-sig")

    print(f"💾 Feature engineered dataset saved to {final_path}")
    print(f"   Total features: {len(products_df.columns)} columns")
    print(f"   Deal Category Breakdown:\n{products_df['deal_category'].value_counts().to_string()}")

    return products_df

if __name__ == "__main__":
    feature_engineering()
