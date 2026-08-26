"""
SmartShop AI — SQLite Database Setup
====================================
Creates `smartshop.db` database and loads featured products, cleaned reviews,
and price history into SQLite tables with indexed query columns.
"""

import os
import sqlite3
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
PROCESSED_DIR = os.path.join(BASE_DIR, "web_scraping", "data", "processed")
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "smartshop.db")

os.makedirs(DB_DIR, exist_ok=True)

def setup_database():
    print("=" * 60)
    print("  Phase 3 — Data Engineering: SQLite Database Setup")
    print("=" * 60)

    products_path = os.path.join(PROCESSED_DIR, "featured_products.csv")
    reviews_path = os.path.join(PROCESSED_DIR, "cleaned_reviews.csv")
    price_hist_path = os.path.join(PROCESSED_DIR, "merged_price_history.csv")

    if not os.path.exists(products_path):
        raise FileNotFoundError(f"Featured products file not found at {products_path}")

    print("📖 Loading processed CSVs for DB import...")
    products_df = pd.read_csv(products_path)
    reviews_df = pd.read_csv(reviews_path)
    price_hist_df = pd.read_csv(price_hist_path)

    print(f"🔌 Connecting to SQLite database at: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Write DataFrames to SQL
    print("💾 Writing `products` table...")
    products_df.to_sql("products", conn, if_exists="replace", index=False)

    print("💾 Writing `reviews` table...")
    reviews_df.to_sql("reviews", conn, if_exists="replace", index=False)

    print("💾 Writing `price_history` table...")
    price_hist_df.to_sql("price_history", conn, if_exists="replace", index=False)

    # 2. Create Indexes for fast querying
    print("⚡ Creating SQL indexes...")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_platform ON products(platform);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_subcategory ON products(subcategory);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_price ON products(price);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_brand ON products(brand);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_product_id ON reviews(product_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_price_hist_product_id ON price_history(product_id);")

    conn.commit()

    # Verify Counts
    cursor.execute("SELECT COUNT(*) FROM products;")
    prod_cnt = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM reviews;")
    rev_cnt = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM price_history;")
    hist_cnt = cursor.fetchone()[0]

    conn.close()

    print(f"\n{'=' * 60}")
    print(f"  ✅ DATABASE CREATED SUCCESSFULLY!")
    print(f"{'=' * 60}")
    print(f"  📂 Database Path: {DB_PATH}")
    print(f"  📊 `products` table: {prod_cnt:,} rows")
    print(f"  💬 `reviews` table:  {rev_cnt:,} rows")
    print(f"  📈 `price_history`:  {hist_cnt:,} rows")
    print(f"{'=' * 60}\n")

if __name__ == "__main__":
    setup_database()
