"""
Shared configuration for all scrapers.
All CSV files are saved to the centralized data/ folder.
"""

import os

# Root of the web scriping project (2 levels up from any scraper subfolder)
# This file lives at: web scriping/config.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Centralized output folder
DATA_DIR = os.path.join(BASE_DIR, "data")

def get_output_dir(website: str, category: str = "") -> str:
    """
    Returns the absolute path to the output folder for a given website + category.
    Creates the folder if it doesn't exist.

    Examples:
        get_output_dir("amazon", "electronic")
        get_output_dir("flipkart", "fashion")
        get_output_dir("myntra")
    """
    path = os.path.join(DATA_DIR, website, category) if category else os.path.join(DATA_DIR, website)
    os.makedirs(path, exist_ok=True)
    return path



