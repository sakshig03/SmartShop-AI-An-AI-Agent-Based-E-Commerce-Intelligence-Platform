"""
Myntra Synthetic Data Generator
"""

import sqlite3
import random
from config.settings import DB_PATH

PRODUCTS = [
    ("HRX by Hrithik Roshan Track Pants", "HRX", "fashion", "trousers", 999, 4.1, 4500),
    ("Roadster Women Joggers", "Roadster", "fashion", "trousers", 799, 4.2, 6200),
    ("Anouk Ethnic Kurti", "Anouk", "fashion", "kurti", 699, 4.3, 8900),
    ("Dressberry Maxi Dress", "Dressberry", "fashion", "dress", 1199, 4.0, 3200),
    ("Mango Puff Sleeve Top", "Mango", "fashion", "top", 2499, 4.2, 780),
    ("Skechers Go Walk 6", "Skechers", "fashion", "shoes", 3999, 4.4, 1200),
    ("Nike Revolution 6", "Nike", "fashion", "sneakers", 4499, 4.5, 890),
    ("H&M Slim Jeans", "H&M", "fashion", "jeans", 2499, 4.1, 2100),
    ("Only Women Blazer", "Only", "fashion", "jacket", 3499, 4.3, 540),
    ("Vero Moda Crop Top", "Vero Moda", "fashion", "top", 1499, 4.2, 1900),
    ("Fabindia Khadi Kurta", "Fabindia", "fashion", "kurti", 1299, 4.4, 670),
    ("Levi's 501 Original Jeans", "Levis", "fashion", "jeans", 3499, 4.6, 3400),
    ("Puma Drift Cat Sneakers", "Puma", "fashion", "sneakers", 5499, 4.2, 760),
    ("Biba Anarkali Kurta", "Biba", "fashion", "kurti", 1799, 4.3, 1100),
    ("Forever 21 Floral Skirt", "Forever 21", "fashion", "skirt", 1299, 4.0, 890),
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
        """, ("myntra", cat, subcat, name, brand,
              price, mrp, disc, rating, reviews))
        inserted += 1

    conn.commit()
    conn.close()
    print(f"[Myntra Generator] Inserted {inserted} products into smartshop.db")


if __name__ == "__main__":
    generate()
