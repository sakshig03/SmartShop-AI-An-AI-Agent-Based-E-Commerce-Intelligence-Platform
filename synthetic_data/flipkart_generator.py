"""
Flipkart Synthetic Data Generator
-----------------------------------
Generates realistic Flipkart product data and inserts into smartshop.db.
Matches the existing products table schema.
Run: python3 synthetic_data/flipkart_generator.py
"""

import sqlite3
import random
from config.settings import DB_PATH

PRODUCTS = [
    ("Lenovo IdeaPad 3 15", "Lenovo", "laptop", "gaming laptop", 45000, 4.1, 1820),
    ("HP Pavilion 14 Core i5", "HP", "laptop", "ultrabook", 55000, 4.3, 2340),
    ("Dell Vostro 3510", "Dell", "laptop", "business laptop", 48000, 4.0, 980),
    ("ASUS TUF Gaming F15", "ASUS", "laptop", "gaming laptop", 62000, 4.4, 3100),
    ("Acer Aspire 5", "Acer", "laptop", "laptop", 38000, 4.2, 1560),
    ("Samsung Galaxy M54", "Samsung", "mobile", "smartphone", 25000, 4.3, 4200),
    ("Redmi Note 13 Pro", "Xiaomi", "mobile", "smartphone", 22000, 4.4, 5600),
    ("OnePlus Nord CE 3 Lite", "OnePlus", "mobile", "smartphone", 18000, 4.1, 3400),
    ("Realme 11 Pro+", "Realme", "mobile", "smartphone", 20000, 4.2, 2800),
    ("Motorola Edge 40", "Motorola", "mobile", "smartphone", 23000, 4.0, 1900),
    ("Sony WH-1000XM5", "Sony", "electronics", "headphone", 28000, 4.6, 1200),
    ("JBL Flip 6", "JBL", "electronics", "speaker", 8999, 4.5, 3400),
    ("boAt Airdopes 141", "boAt", "electronics", "earphone", 1299, 4.2, 12000),
    ("Fossil Gen 6", "Fossil", "electronics", "smartwatch", 18000, 4.1, 760),
    ("Nikon D3500 DSLR", "Nikon", "electronics", "camera", 32000, 4.4, 540),
]


def generate():
    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    inserted = 0
    for (name, brand, cat, subcat, base_price, rating, reviews) in PRODUCTS:
        price = round(base_price * random.uniform(0.92, 1.08), -1)
        mrp   = round(price * random.uniform(1.05, 1.3), -1)
        disc  = round((mrp - price) / mrp * 100, 1)

        cur.execute("""
            INSERT INTO products
            (platform, category, subcategory, name, brand,
             price, mrp, discount_pct, rating, num_reviews)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, ("flipkart", cat, subcat, name, brand,
              price, mrp, disc, rating, reviews))
        inserted += 1

    conn.commit()
    conn.close()
    print(f"[Flipkart Generator] Inserted {inserted} products into smartshop.db")


if __name__ == "__main__":
    generate()
