"""
Ajio Synthetic Data Generator
"""

import sqlite3
import random
from config.settings import DB_PATH

PRODUCTS = [
    ("Tommy Hilfiger Slim Fit Jeans", "Tommy Hilfiger", "fashion", "jeans", 3499, 4.3, 1800),
    ("Zara Linen Shirt", "Zara", "fashion", "shirt", 2499, 4.2, 1200),
    ("H&M Oversized T-Shirt", "H&M", "fashion", "tshirt", 999, 4.1, 3400),
    ("Levis 511 Slim Jeans", "Levis", "fashion", "jeans", 2799, 4.5, 4200),
    ("Jack & Jones Casual Shirt", "Jack & Jones", "fashion", "shirt", 1299, 4.0, 2100),
    ("Nike Air Max 270", "Nike", "fashion", "sneakers", 9999, 4.6, 890),
    ("Adidas Ultraboost 22", "Adidas", "fashion", "sneakers", 12999, 4.5, 650),
    ("Puma RS-X", "Puma", "fashion", "sneakers", 6499, 4.3, 1100),
    ("Roadster Hoodie", "Roadster", "fashion", "hoodie", 1799, 4.2, 2800),
    ("Mango Floral Dress", "Mango", "fashion", "dress", 2999, 4.1, 760),
    ("W Kurti", "W", "fashion", "kurti", 899, 4.3, 5600),
    ("Biba Silk Saree", "Biba", "fashion", "saree", 3499, 4.4, 430),
    ("Allen Solly Formal Trousers", "Allen Solly", "fashion", "trousers", 1599, 4.0, 1900),
    ("Campus Running Shoes", "Campus", "fashion", "shoes", 1299, 4.2, 7800),
    ("United Colors of Benetton Jacket", "UCB", "fashion", "jacket", 3999, 4.1, 560),
]


def generate():
    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    inserted = 0
    for (name, brand, cat, subcat, base_price, rating, reviews) in PRODUCTS:
        price = round(base_price * random.uniform(0.9, 1.1), -1)
        mrp   = round(price * random.uniform(1.1, 1.5), -1)
        disc  = round((mrp - price) / mrp * 100, 1)

        cur.execute("""
            INSERT INTO products
            (platform, category, subcategory, name, brand,
             price, mrp, discount_pct, rating, num_reviews)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, ("ajio", cat, subcat, name, brand,
              price, mrp, disc, rating, reviews))
        inserted += 1

    conn.commit()
    conn.close()
    print(f"[Ajio Generator] Inserted {inserted} products into smartshop.db")


if __name__ == "__main__":
    generate()
