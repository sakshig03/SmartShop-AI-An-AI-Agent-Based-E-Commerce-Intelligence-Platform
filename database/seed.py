"""
Database Seed Script
---------------------
Runs all synthetic data generators to populate the DB.
Usage: PYTHONPATH=. python3 database/seed.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from synthetic_data.flipkart_generator import generate as seed_flipkart
from synthetic_data.ajio_generator     import generate as seed_ajio
from synthetic_data.myntra_generator   import generate as seed_myntra
from synthetic_data.nykaa_generator    import generate as seed_nykaa


def seed_all():
    print("🌱 Seeding SmartShop DB with synthetic platform data...\n")
    seed_flipkart()
    seed_ajio()
    seed_myntra()
    seed_nykaa()
    print("\n✅ All synthetic data seeded successfully.")


if __name__ == "__main__":
    seed_all()
