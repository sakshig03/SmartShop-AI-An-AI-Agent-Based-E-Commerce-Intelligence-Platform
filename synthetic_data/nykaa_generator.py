"""
Nykaa Synthetic Data Generator
"""

import sqlite3
import random
from config.settings import DB_PATH

PRODUCTS = [
    ("Lakme 9 to 5 Foundation", "Lakme", "beauty", "foundation", 545, 4.3, 6700),
    ("Maybelline Fit Me Foundation", "Maybelline", "beauty", "foundation", 399, 4.4, 12000),
    ("L'Oreal Paris Kajal", "LOreal", "beauty", "kajal", 149, 4.5, 18000),
    ("MAC Matte Lipstick", "MAC", "beauty", "lipstick", 1800, 4.6, 3400),
    ("Nykaa So Matte Lipstick", "Nykaa", "beauty", "lipstick", 349, 4.2, 8900),
    ("Minimalist Vitamin C Serum 10%", "Minimalist", "beauty", "serum", 599, 4.6, 22000),
    ("Plum Grape Seed Moisturizer", "Plum", "beauty", "moisturizer", 595, 4.4, 5600),
    ("WOW Skin Science ACV Shampoo", "WOW", "beauty", "shampoo", 349, 4.3, 9800),
    ("Tresemme Keratin Smooth Conditioner", "Tresemme", "beauty", "conditioner", 275, 4.1, 7200),
    ("Forest Essentials Sunscreen SPF 50", "Forest Essentials", "beauty", "sunscreen", 1200, 4.5, 1800),
    ("Biotique Bio Coconut Whitening Cream", "Biotique", "beauty", "cream", 199, 4.0, 4300),
    ("Dove Body Lotion", "Dove", "beauty", "lotion", 245, 4.3, 11000),
    ("Mamaearth Vitamin C Face Wash", "Mamaearth", "beauty", "face wash", 299, 4.4, 15000),
    ("The Ordinary Niacinamide 10%", "The Ordinary", "beauty", "serum", 799, 4.7, 9200),
    ("Sugar Cosmetics Kohl Me Crazy", "Sugar", "beauty", "kajal", 275, 4.4, 6700),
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
        """, ("nykaa", cat, subcat, name, brand,
              price, mrp, disc, rating, reviews))
        inserted += 1

    conn.commit()
    conn.close()
    print(f"[Nykaa Generator] Inserted {inserted} products into smartshop.db")


if __name__ == "__main__":
    generate()
