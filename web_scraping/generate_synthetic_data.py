#!/usr/bin/env python3
"""
SmartShop AI — Synthetic Data Generator
========================================
Generates ~60,000 product rows + ~180,000 review rows
across Amazon, Flipkart, Ajio, Myntra, and Nykaa.

Usage: python generate_synthetic_data.py
"""

import pandas as pd
import numpy as np
import random
import os
import time
from datetime import datetime, timedelta

# ============================================================
# SETUP
# ============================================================

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "data", "generated")
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 60)
print("  SmartShop AI — Synthetic Data Generator")
print("=" * 60)

# ============================================================
# 1. BRAND CONFIGURATIONS
# ============================================================

LAPTOP_BRANDS = {
    "HP": ["Pavilion", "Victus", "Omen", "Envy", "ProBook", "EliteBook", "Omnibook"],
    "Dell": ["Inspiron", "Vostro", "Latitude", "XPS", "G15", "Alienware"],
    "Lenovo": ["IdeaPad", "ThinkPad", "ThinkBook", "Legion", "Yoga", "LOQ"],
    "ASUS": ["Vivobook", "Zenbook", "ROG Strix", "TUF Gaming", "ProArt", "ExpertBook"],
    "Acer": ["Aspire", "Nitro", "Swift", "Predator", "Spin"],
    "Apple": ["MacBook Air M2", "MacBook Air M3", "MacBook Pro M3", "MacBook Pro M4"],
    "MSI": ["GF63", "Katana", "Raider", "Stealth", "Modern", "Creator"],
    "Samsung": ["Galaxy Book3", "Galaxy Book4", "Galaxy Book4 Pro"],
    "Xiaomi": ["Notebook Pro", "Notebook Ultra", "RedmiBook 15"],
    "LG": ["Gram 14", "Gram 16", "Gram 17"],
}

MOBILE_BRANDS = {
    "Samsung": ["Galaxy S24", "Galaxy S24 Ultra", "Galaxy A55", "Galaxy A35",
                "Galaxy M35", "Galaxy M15", "Galaxy F15", "Galaxy F55"],
    "Apple": ["iPhone 16", "iPhone 16 Pro", "iPhone 16 Pro Max",
              "iPhone 15", "iPhone 15 Pro", "iPhone SE 4"],
    "Xiaomi": ["14T Pro", "14T", "Redmi Note 14 Pro+", "Redmi Note 14",
               "Redmi 14C", "POCO F6 Pro", "POCO X7"],
    "OnePlus": ["13", "13R", "12R", "Nord 4", "Nord CE 4 Lite"],
    "Realme": ["GT 7 Pro", "GT 7", "Narzo 70 Pro", "13 Pro+", "C67"],
    "Vivo": ["V40 Pro", "V40", "T3 Pro", "T3x", "Y300"],
    "OPPO": ["Reno 12 Pro", "Reno 12", "Find X8", "A3 Pro", "K12x"],
    "Motorola": ["Edge 50 Pro", "Edge 50", "Moto G85", "Moto G64", "Razr 50"],
    "Nothing": ["Phone 2a Plus", "Phone 2a", "Phone 2", "CMF Phone 1"],
    "Google": ["Pixel 9 Pro", "Pixel 9", "Pixel 8a"],
    "iQOO": ["13", "Neo 9 Pro", "Z9 Turbo", "Z9x"],
    "POCO": ["F6 Pro", "F6", "X7 Pro", "M7 Pro", "C75"],
}

HEADPHONE_BRANDS = {
    "Sony": ["WH-1000XM5", "WH-CH720N", "WF-1000XM5", "WH-CH520", "MDR-ZX110"],
    "JBL": ["Tune 770NC", "Tune 520BT", "Live Pro 2", "Wave Beam", "Tune Flex"],
    "Bose": ["QuietComfort Ultra", "QuietComfort 45", "Sport Earbuds", "SoundLink Flex"],
    "boAt": ["Rockerz 450", "Rockerz 550", "Airdopes 141", "BassHeads 100",
             "Immortal 150", "Nirvana 751", "Storm Call"],
    "Noise": ["Buds VS104", "Air Buds Pro 3", "ColorFit Pro 5", "Buds Connect"],
    "Samsung": ["Galaxy Buds FE", "Galaxy Buds2 Pro", "Galaxy Buds3"],
    "Apple": ["AirPods Pro 2", "AirPods 3", "AirPods Max"],
    "OnePlus": ["Buds 3 Pro", "Buds 3", "Buds Pro 2", "Nord Buds 3"],
    "Sennheiser": ["HD 450BT", "Momentum 4", "CX Plus", "Accentum Plus"],
    "Skullcandy": ["Crusher Evo", "Dime 3", "Hesh ANC", "Grind"],
}

AC_BRANDS = ["Daikin", "LG", "Samsung", "Voltas", "Blue Star",
             "Carrier", "Hitachi", "Panasonic", "Lloyd", "Godrej"]
MICROWAVE_BRANDS = ["Samsung", "LG", "IFB", "Panasonic", "Whirlpool",
                    "Godrej", "Bajaj", "Morphy Richards"]
REFRIGERATOR_BRANDS = ["Samsung", "LG", "Whirlpool", "Haier", "Godrej",
                       "Bosch", "Hitachi", "Panasonic", "Voltas"]
WASHING_MACHINE_BRANDS = ["Samsung", "LG", "Whirlpool", "Bosch", "IFB",
                          "Haier", "Godrej", "Panasonic"]
WATER_PURIFIER_BRANDS = ["Kent", "Aquaguard", "Pureit", "Livpure",
                         "Blue Star", "AO Smith", "Havells", "Tata Swach"]

MEN_FASHION_BRANDS = [
    "Allen Solly", "Van Heusen", "Peter England", "Raymond", "Levi's",
    "H&M", "US Polo Assn", "Tommy Hilfiger", "Jack & Jones", "PUMA",
    "Nike", "Adidas", "Roadster", "Dennis Lingo", "Campus Sutra",
    "Highlander", "Mast & Harbour", "WROGN", "Red Tape", "Wildcraft",
    "United Colors of Benetton", "Arrow", "Louis Philippe", "Pepe Jeans",
    "Flying Machine", "Spykar", "Wrangler", "Lee", "Numero Uno", "HRX",
]

WOMEN_FASHION_BRANDS = [
    "AND", "W", "Biba", "Libas", "FabIndia", "Global Desi", "Aurelia",
    "Vero Moda", "ONLY", "H&M", "Zara", "Forever 21", "Anouk", "Janasya",
    "AKS", "Ishin", "KALINI", "Sangria", "AHIKA", "Idalia", "Mango",
    "Marks & Spencer", "Van Heusen Woman", "Allen Solly Woman",
    "Chemistry", "DressBerry", "Tokyo Talkies", "Sassafras", "StalkBuyLove",
    "Sztori",
]

MAKEUP_BRANDS = [
    "Lakme", "Maybelline", "MAC", "L'Oreal Paris", "Nykaa Cosmetics",
    "Colorbar", "Sugar Cosmetics", "Faces Canada", "NYX Professional",
    "Revlon", "Huda Beauty", "Insight Cosmetics", "Swiss Beauty", "MARS",
    "Blue Heaven",
]

SKINCARE_BRANDS = [
    "Mamaearth", "Plum", "The Ordinary", "Neutrogena", "Cetaphil",
    "Minimalist", "Forest Essentials", "Biotique", "Dot & Key", "L'Oreal Paris",
    "Olay", "Pond's", "Garnier", "Kama Ayurveda", "mCaffeine",
]

HAIRCARE_BRANDS = [
    "L'Oreal Paris", "Dove", "TRESemme", "Pantene", "Head & Shoulders",
    "Mamaearth", "WOW Skin Science", "Forest Essentials", "Biotique",
    "Indulekha", "Parachute Advansed", "Kama Ayurveda", "Matrix",
]

BATH_BRANDS = [
    "Dove", "Nivea", "The Body Shop", "Forest Essentials", "Biotique",
    "Bath & Body Works", "Fiama", "Pears", "Lux", "Himalaya",
]

FRAGRANCE_BRANDS = [
    "Versace", "Calvin Klein", "Hugo Boss", "Park Avenue", "Wild Stone",
    "Davidoff", "Burberry", "Denver", "Fogg", "Engage", "Set Wet",
    "Forest Essentials", "Bella Vita Luxury", "Beardo", "The Man Company",
]

# ============================================================
# 2. SPECIFICATION OPTIONS
# ============================================================

PROCESSORS = {
    "Intel": ["Core i3-1215U", "Core i3-1315U", "Core i5-1235U", "Core i5-1335U",
              "Core i5-1340P", "Core i7-1355U", "Core i7-1360P", "Core i7-13700H",
              "Core i9-13900H", "Core i5-14500HX", "Core i7-14700HX"],
    "AMD": ["Ryzen 3 7320U", "Ryzen 5 7520U", "Ryzen 5 7535HS", "Ryzen 5 7640HS",
            "Ryzen 7 7735HS", "Ryzen 7 7840HS", "Ryzen 9 7945HX",
            "Ryzen 5 8645HS", "Ryzen 7 8845HS"],
    "Apple": ["M2", "M2 Pro", "M3", "M3 Pro", "M3 Max", "M4"],
    "Qualcomm": ["Snapdragon X Elite", "Snapdragon X Plus", "Snapdragon X"],
}

RAM_OPTIONS = [4, 8, 12, 16, 32, 64]
RAM_WEIGHTS = [5, 30, 15, 30, 15, 5]
STORAGE_OPTIONS = [256, 512, 1024, 2048]
STORAGE_WEIGHTS = [10, 45, 35, 10]
SCREEN_SIZES = [13.3, 14.0, 15.6, 16.0, 17.3]
DISPLAY_TYPES = ["FHD IPS", "FHD IPS Anti-Glare", "QHD IPS", "OLED", "2K WUXGA IPS", "4K UHD"]
LAPTOP_COLORS = ["Silver", "Space Grey", "Black", "White", "Blue", "Platinum Grey"]

MOBILE_RAM = [3, 4, 6, 8, 12, 16]
MOBILE_RAM_W = [5, 20, 25, 30, 15, 5]
MOBILE_STORAGE = [64, 128, 256, 512]
MOBILE_STORAGE_W = [15, 35, 35, 15]
MOBILE_DISPLAY = ["AMOLED", "Super AMOLED", "Dynamic AMOLED 2X", "LCD", "IPS LCD", "OLED", "LTPO OLED"]
MOBILE_COLORS = ["Black", "Blue", "White", "Silver", "Gold", "Green", "Purple",
                 "Red", "Lavender", "Coral", "Titanium Grey", "Mint"]

HEADPHONE_TYPES = ["Over-Ear", "On-Ear", "In-Ear (Wired)", "TWS (True Wireless)"]
HEADPHONE_TYPE_W = [25, 10, 20, 45]
CONNECTIVITY_OPTIONS = ["Bluetooth 5.0", "Bluetooth 5.2", "Bluetooth 5.3", "Wired 3.5mm",
                        "Wired + Bluetooth", "USB-C Wired"]

AC_TYPES = ["Split Inverter", "Split Non-Inverter", "Window"]
AC_CAPACITIES = [0.8, 1.0, 1.5, 2.0]
ENERGY_STARS = [3, 4, 5]
AC_FEATURES = ["Copper Condenser", "PM 2.5 Filter", "Wi-Fi Control", "4-Way Swing",
               "Stabilizer Free Operation", "Dust Filter", "Anti-Bacterial Filter",
               "Convertible Cooling", "AI Smart Cooling"]

MICROWAVE_TYPES = ["Solo", "Grill", "Convection"]
MICROWAVE_CAPACITIES = [20, 23, 25, 28, 30, 32]

FRIDGE_TYPES = ["Single Door", "Double Door", "Side-by-Side", "Triple Door", "Mini"]
FRIDGE_CAPACITIES = [180, 192, 215, 235, 253, 260, 280, 300, 325, 350, 400, 500, 650]

WM_TYPES = ["Front Load", "Top Load", "Semi-Automatic"]
WM_CAPACITIES = [6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 10.0]

WP_METHODS = ["RO", "RO+UV", "RO+UV+UF", "UV", "Gravity", "RO+UV+UF+TDS"]
WP_CAPACITIES = [5, 7, 8, 10, 12, 15]

FASHION_COLORS = ["Black", "Navy Blue", "White", "Grey", "Maroon", "Olive Green",
                  "Red", "Pink", "Yellow", "Teal", "Beige", "Brown", "Khaki",
                  "Lavender", "Peach", "Mustard", "Coral", "Sky Blue", "Wine",
                  "Charcoal", "Cream", "Forest Green", "Rust", "Burgundy"]
FASHION_MATERIALS = ["100% Cotton", "Cotton Blend", "Polyester", "Denim", "Linen",
                     "Silk", "Rayon", "Georgette", "Crepe", "Chiffon", "Leather",
                     "Synthetic", "Canvas", "Nylon", "Wool Blend", "Viscose",
                     "Lycra Blend", "Terry Cotton", "Chambray"]
PATTERNS = ["Solid", "Striped", "Checked", "Printed", "Graphic Print",
            "Floral", "Polka Dots", "Abstract", "Geometric", "Colorblock",
            "Self Design", "Paisley", "Ethnic Motifs", "Typography"]
FIT_TYPES = ["Regular Fit", "Slim Fit", "Oversized", "Relaxed Fit",
             "Tailored Fit", "Skinny Fit", "Comfort Fit", "Straight Fit"]
OCCASIONS = ["Casual", "Formal", "Party", "Sports", "Ethnic", "Festive",
             "Beach", "Lounge", "Daily Wear", "Office Wear"]
SIZES_APPAREL = ["XS, S, M, L, XL", "S, M, L, XL, XXL", "M, L, XL, XXL, 3XL",
                 "S, M, L, XL", "XS, S, M, L, XL, XXL"]
SIZES_BOTTOM = ["28, 30, 32, 34, 36", "28, 30, 32, 34, 36, 38",
                "30, 32, 34, 36, 38, 40", "26, 28, 30, 32, 34"]
SIZES_SHOES = ["6, 7, 8, 9, 10", "6, 7, 8, 9, 10, 11",
               "3, 4, 5, 6, 7, 8", "5, 6, 7, 8, 9"]

BEAUTY_SHADES = {
    "lipstick": ["Nude Pink", "Classic Red", "Berry Wine", "Coral Crush", "Mauve Magic",
                 "Plum Passion", "Rose Petal", "Brown Sugar", "Cherry Pop", "Brick Red",
                 "Peach Glow", "Ruby Rush", "Sunset Orange", "Mocha Dream", "Pink Wink"],
    "foundation": ["Ivory Fair", "Porcelain", "Natural Beige", "Sand", "Golden Medium",
                   "Warm Honey", "Caramel", "Toffee", "Chestnut", "Deep Cocoa",
                   "Vanilla", "Almond", "Hazelnut", "Espresso", "Mahogany"],
    "blush": ["Peach Pink", "Coral Sunset", "Rose Quartz", "Berry Blush", "Soft Mauve",
              "Warm Bronze", "Pink Flush", "Dusty Rose", "Apricot Glow", "Plum Pop"],
    "eyeshadow_palette": ["Neutral Nudes", "Smoky Nights", "Sunset Vibes", "Rose Gold",
                          "Earth Tones", "Berry Tones", "Metallic Glam", "Pastel Dreams"],
    "compact_powder": ["Ivory", "Natural", "Beige", "Sand", "Honey", "Shell"],
}
SKIN_TYPES = ["All Skin Types", "Oily Skin", "Dry Skin", "Combination Skin",
              "Sensitive Skin", "Normal Skin", "Acne-Prone Skin"]
FINISH_TYPES = ["Matte", "Dewy", "Satin", "Glossy", "Natural", "Radiant", "Semi-Matte"]
VOLUMES_ML = [10, 15, 25, 30, 50, 75, 100, 150, 200, 250, 300, 400, 500]

COUNTRIES = ["India", "China", "Vietnam", "Bangladesh", "Japan",
             "South Korea", "Taiwan", "Indonesia", "Thailand",
             "Germany", "USA", "France", "Italy"]

# ============================================================
# 3. REVIEWER NAMES & REVIEW TEMPLATES
# ============================================================

FIRST_NAMES = [
    "Aarav", "Aditi", "Aditya", "Akash", "Amit", "Amrita", "Ananya",
    "Anjali", "Ankita", "Arjun", "Deepak", "Divya", "Gaurav", "Harish",
    "Ishaan", "Kavya", "Kiran", "Lakshmi", "Manish", "Maya", "Meera",
    "Mohit", "Nandini", "Neha", "Nikhil", "Nisha", "Pooja", "Priya",
    "Rahul", "Rajesh", "Ravi", "Rohan", "Rohit", "Sakshi", "Sandeep",
    "Sanjay", "Shreya", "Siddharth", "Sneha", "Sunil", "Tanvi", "Varun",
    "Vikram", "Vinay", "Vivek", "Yash", "Zoya", "Kunal", "Ritika",
    "Harsh", "Swati", "Preeti", "Rajat", "Komal", "Tushar", "Payal",
    "Vikas", "Shivani", "Abhishek", "Megha", "Rishabh", "Ananya",
    "Diya", "Sahil", "Tanya", "Pawan", "Jyoti", "Arun", "Bhavna",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy",
    "Nair", "Iyer", "Joshi", "Desai", "Chauhan", "Mishra", "Pandey",
    "Agarwal", "Mehta", "Shah", "Jain", "Rao", "Malhotra", "Kapoor",
    "Saxena", "Tiwari", "Yadav", "Banerjee", "Das", "Ghosh", "Roy",
    "Kulkarni", "Patil", "Shinde", "More", "Pawar", "Bhatia", "Khanna",
    "Srivastava", "Mukherjee", "Pillai", "Menon", "Kaur", "Thakur",
]

ASPECTS = {
    "laptops": {
        "positive": [
            "Performance is blazing fast with no lag at all",
            "Battery backup is outstanding, lasts the whole day",
            "Display quality is vibrant and crisp",
            "Build quality feels premium and sturdy",
            "Keyboard is very comfortable for long typing sessions",
            "Multitasking is buttery smooth even with 20+ tabs",
            "Boot time is incredibly fast thanks to the SSD",
            "Fan noise is minimal even under heavy load",
            "Webcam quality is decent for video calls",
            "Trackpad is smooth and responsive",
        ],
        "negative": [
            "Performance is sluggish for the price paid",
            "Battery drains within 3 hours of normal use",
            "Display is dim and colors look washed out",
            "Laptop heats up significantly during basic tasks",
            "Keyboard flex is noticeable and feels cheap",
            "Trackpad is too small and not responsive",
            "Fan makes a lot of noise constantly",
            "Heavy and not portable at all for daily carry",
            "Speaker quality is very tinny and low volume",
            "Software bloatware slows everything down",
        ],
    },
    "mobiles": {
        "positive": [
            "Camera quality is exceptional in all lighting",
            "Battery easily lasts a full day with heavy use",
            "Display is vibrant and colors pop beautifully",
            "Gaming performance is incredibly smooth",
            "Charging speed is amazing, 0-100 in 30 minutes",
            "UI is clean, snappy and completely lag-free",
            "Build quality is premium, feels great in hand",
            "5G speeds are impressively fast in my area",
            "Fingerprint sensor is lightning quick",
            "Stereo speakers sound rich and loud",
        ],
        "negative": [
            "Camera struggles badly in low light conditions",
            "Battery drains fast with social media usage",
            "Gets uncomfortably warm while gaming",
            "Speaker quality is below average and tinny",
            "Too many pre-installed apps that can't be removed",
            "Screen brightness is insufficient in sunlight",
            "Selfie camera quality is disappointing for the price",
            "Face unlock is slow and unreliable in dim light",
            "No headphone jack is very inconvenient",
            "Software updates are infrequent and late",
        ],
    },
    "headphones": {
        "positive": [
            "Sound quality is crystal clear with rich detail",
            "Noise cancellation is top notch, blocks everything",
            "Battery lasts 30+ hours on a single charge",
            "Extremely comfortable even after hours of use",
            "Bass is deep, punchy and satisfying",
            "Call quality is excellent, mic picks up clearly",
            "Bluetooth connection is rock solid, no drops",
            "Touch controls are intuitive and responsive",
        ],
        "negative": [
            "Sound is muddy and distorted at high volume",
            "ANC is disappointingly weak especially outdoors",
            "Ear cups get sweaty after 30 minutes",
            "Bluetooth keeps disconnecting randomly",
            "Bass is overwhelming and drowns out mids",
            "Mic quality is poor, callers can't hear me well",
            "Uncomfortable pressure on ears after short use",
            "Battery life is much less than advertised",
        ],
    },
    "home_appliances": {
        "positive": [
            "Cooling/performance is powerful and very efficient",
            "Extremely energy efficient, electricity bill dropped",
            "Build quality is solid, feels durable and robust",
            "Installation was hassle-free and quick",
            "Runs very quietly even at full capacity",
            "Smart features and app control are very useful",
            "Design looks sleek and modern in the kitchen",
            "After-sales service from brand was excellent",
        ],
        "negative": [
            "Noise level is much higher than expected",
            "Installation was a nightmare, took 3 visits",
            "Power consumption seems higher than rated",
            "Remote control buttons are confusing to use",
            "Stopped working within 3 months of purchase",
            "Customer service is unresponsive and unhelpful",
            "Size is larger than mentioned in specifications",
            "Plastic parts feel flimsy and cheaply made",
        ],
    },
    "fashion": {
        "positive": [
            "Fabric quality is premium and feels luxurious",
            "Fit is perfect, matches the size chart exactly",
            "Color is exactly as shown in the product images",
            "Very comfortable to wear throughout the day",
            "Stitching quality is excellent, no loose threads",
            "Material is breathable and soft on skin",
            "Looks even better in person than online photos",
            "Got so many compliments wearing this outfit",
        ],
        "negative": [
            "Fabric feels thin, cheap and see-through",
            "Size runs much smaller than the chart shows",
            "Color faded significantly after the first wash",
            "Material is not breathable, very uncomfortable",
            "Stitching came apart within a week of wearing",
            "Totally different from what was shown in images",
            "Smells strongly of chemicals even after washing",
            "Wrinkles easily and looks shabby quickly",
        ],
    },
    "beauty": {
        "positive": [
            "Texture is smooth, lightweight and non-greasy",
            "Stays on beautifully for 8+ hours without fading",
            "Gives a gorgeous natural finish to the skin",
            "Fragrance is absolutely divine and long-lasting",
            "Skin feels soft, hydrated and healthy after use",
            "Visible results within just 2 weeks of use",
            "Packaging is elegant, perfect for gifting too",
            "No irritation even on my sensitive skin",
        ],
        "negative": [
            "Caused breakouts and irritation on my skin",
            "Fragrance fades away within just an hour",
            "Packaging arrived damaged and product leaked",
            "Not suitable for sensitive skin at all",
            "Color/shade is completely different from shown",
            "Made my skin dry and flaky after a few uses",
            "Overpriced for the quantity you get in the tube",
            "Expired product was delivered to me, very upset",
        ],
    },
}

REVIEW_POSITIVE = [
    "Excellent product! {aspect}. Highly recommend to everyone.",
    "Very happy with this purchase. {aspect}. Complete value for money!",
    "Amazing quality! {aspect}. Will definitely buy again from this brand.",
    "Best product in this price range. {aspect}. Totally worth it!",
    "Love it! {aspect}. Delivery was super fast and packaging was perfect.",
    "Superb product. {aspect}. My whole family loves it.",
    "Outstanding quality! {aspect}. Worth every single rupee spent.",
    "Perfect! Exactly what I was looking for. {aspect}.",
    "Great buy during the sale. {aspect}. Very satisfied overall.",
    "Top notch quality and performance. {aspect}. Better than I expected.",
    "Brilliant product. {aspect}. Already recommended it to my friends.",
    "Absolutely stunning! {aspect}. Exceeded all my expectations honestly.",
]

REVIEW_NEUTRAL = [
    "Decent product for the price. {aspect}. Could be improved though.",
    "Average quality overall. {aspect}. Gets the job done but nothing special.",
    "It's okay for the price point. {aspect}. Expected slightly more.",
    "Good but not great. {aspect}. Better alternatives exist out there.",
    "Mixed feelings about this one. {aspect}. Would give it a 3 out of 5.",
    "Acceptable quality. {aspect}. Not exceptional but not terrible either.",
    "Fair product. {aspect}. Some things definitely could be improved upon.",
    "Not bad for what you pay. {aspect}. Does the basic job required.",
]

REVIEW_NEGATIVE = [
    "Very disappointed with this purchase. {aspect}. Not worth the money.",
    "Poor quality product overall. {aspect}. Returning this immediately.",
    "Complete waste of money. {aspect}. Please don't buy this product.",
    "Terrible experience. {aspect}. Customer service was unhelpful too.",
    "Not as described on the website. {aspect}. Product looks totally different.",
    "Broke within the first week of use. {aspect}. Very poor build quality.",
    "Avoid this product at all costs. {aspect}. I deeply regret buying this.",
    "Pathetic quality for the price charged. {aspect}. Total scam in my opinion.",
]

# ============================================================
# 4. PRICE RANGES (min, max in INR)
# ============================================================

PRICE_RANGES = {
    "laptops": (25000, 250000), "mobiles": (7000, 150000),
    "headphones": (400, 35000),
    "ac": (22000, 85000), "microwave_ovens": (3500, 30000),
    "refrigerators": (10000, 100000), "washing_machines": (8000, 65000),
    "water_purifiers": (3000, 25000),
    "mens_tshirts": (250, 3500), "mens_jeans": (600, 5500),
    "mens_shoes": (500, 15000), "womens_tops": (250, 3500),
    "womens_jeans": (600, 5500), "womens_shoes": (500, 12000),
    "womens_tshirts": (250, 3500), "backpacks": (400, 6000),
    "shirts": (400, 4000), "sneakers": (800, 15000),
    "tshirts": (250, 3500), "sandals": (300, 3500),
    "ethnic_kurta": (500, 5000), "trousers": (500, 4500),
    "jeans": (600, 5500), "kurti_sets": (500, 5500),
    "tops": (250, 3500), "jewellery": (200, 12000),
    "lipstick": (200, 2800), "foundation": (300, 4500),
    "mascara": (200, 2000), "eyeshadow_palette": (350, 5000),
    "compact_powder": (150, 2200), "blush": (250, 2500),
    "face_wash": (120, 1500), "moisturizer": (200, 3000),
    "sunscreen": (200, 2500), "serum": (300, 4000),
    "face_mask": (100, 1200), "shampoo": (100, 1500),
    "conditioner": (150, 1500), "hair_oil": (100, 1200),
    "hair_serum": (250, 2000), "body_wash": (120, 1200),
    "body_lotion": (150, 1500), "soap": (30, 500),
    "perfume_men": (500, 12000), "perfume_women": (500, 12000),
    "deodorant": (100, 800), "body_mist": (200, 2000),
}

# ============================================================
# 5. HELPER FUNCTIONS
# ============================================================

def random_reviewer():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def random_date(start_year=2024, end_year=2026):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 7, 20)
    delta = (end - start).days
    return (start + timedelta(days=random.randint(0, delta))).strftime("Reviewed in India on %d %B %Y")

def random_price(subcat):
    low, high = PRICE_RANGES.get(subcat, (500, 5000))
    mu = np.log((low + high) / 2.5)
    price = int(np.exp(np.random.normal(mu, 0.45)))
    return max(low, min(high, round(price, -1)))  # round to nearest 10

def random_mrp(price):
    return int(price * random.uniform(1.08, 1.72))

def random_rating():
    r = np.random.normal(3.9, 0.65)
    return round(max(1.0, min(5.0, r)), 1)

def random_review_count():
    return max(0, min(50000, int(np.random.exponential(180))))

def random_bought():
    opts = ["", "50+", "100+", "200+", "300+", "500+", "1K+", "2K+", "5K+", "10K+"]
    wts = [30, 15, 12, 10, 10, 8, 6, 5, 3, 1]
    return random.choices(opts, weights=wts, k=1)[0]

def random_warranty(category):
    if category in ["electronics", "home_appliances"]:
        return random.choice(["1 Year Manufacturer Warranty",
                              "2 Year Manufacturer Warranty",
                              "1 Year Brand Warranty",
                              "3 Year Comprehensive Warranty"])
    return random.choice(["", "30 Day Return", "6 Month Warranty", ""])

def base_product(pid, platform, category, subcategory, name, brand, price):
    mrp = random_mrp(price)
    return {
        "product_id": pid, "platform": platform,
        "category": category, "subcategory": subcategory,
        "name": name, "brand": brand,
        "price": price, "mrp": mrp,
        "discount_pct": round((1 - price / mrp) * 100),
        "rating": random_rating(),
        "num_reviews": random_review_count(),
        "bought_past_month": random_bought(),
        "image_url": f"https://smartshop-images.example.com/{platform}/{pid}.jpg",
        "country_of_origin": "", "warranty": "",
        "gender": "", "color": "", "material": "", "weight_kg": np.nan,
        # Electronics
        "operating_system": "", "processor_brand": "", "processor_type": "",
        "ram_gb": np.nan, "storage_gb": np.nan, "screen_size_inches": np.nan,
        "battery_life_hours": np.nan, "model_year": np.nan,
        # Mobile
        "battery_mah": np.nan, "front_camera_mp": np.nan,
        "rear_camera_mp": np.nan, "network_type": "",
        # Headphone
        "headphone_type": "", "connectivity": "", "noise_cancellation": "",
        # Appliance
        "capacity": "", "power_watts": np.nan,
        "energy_rating_stars": np.nan, "installation_type": "",
        # Fashion
        "size_available": "", "pattern": "", "fit_type": "", "occasion": "",
        # Beauty
        "skin_type": "", "shade": "", "volume_ml": np.nan,
        "spf": np.nan, "finish_type": "",
        # EMI
        "emi_per_month": np.nan,
    }

# ============================================================
# 6. PRODUCT GENERATORS
# ============================================================

def gen_laptop(pid, platform):
    brand = random.choice(list(LAPTOP_BRANDS.keys()))
    series = random.choice(LAPTOP_BRANDS[brand])
    if brand == "Apple":
        pb = "Apple"
    elif random.random() < 0.08:
        pb = "Qualcomm"
    else:
        pb = random.choices(["Intel", "AMD"], weights=[60, 40])[0]
    proc = random.choice(PROCESSORS[pb])
    ram = random.choices(RAM_OPTIONS, weights=RAM_WEIGHTS)[0]
    storage = random.choices(STORAGE_OPTIONS, weights=STORAGE_WEIGHTS)[0]
    screen = random.choice(SCREEN_SIZES)
    display = random.choice(DISPLAY_TYPES)
    os_type = "macOS" if brand == "Apple" else random.choice(["Windows 11 Home", "Windows 11 Pro"])
    color = random.choice(LAPTOP_COLORS)
    weight = round(random.uniform(1.2, 2.8), 2)
    battery = round(random.uniform(4.0, 14.0), 1)
    year = random.choices([2024, 2025, 2026], weights=[20, 50, 30])[0]
    price = random_price("laptops")
    st = "SSD" if storage <= 1024 else "SSD"
    name = (f"{brand} {series}, {proc} ({ram}GB RAM/{storage}GB {st}) "
            f"{screen}\" {display}, {os_type}, {color}, {weight}kg")
    p = base_product(pid, platform, "electronics", "laptops", name, brand, price)
    p.update({"color": color, "weight_kg": weight,
              "warranty": random_warranty("electronics"),
              "country_of_origin": random.choices(["China", "India", "Taiwan"], weights=[60, 25, 15])[0],
              "operating_system": os_type, "processor_brand": pb, "processor_type": proc,
              "ram_gb": ram, "storage_gb": storage, "screen_size_inches": screen,
              "battery_life_hours": battery, "model_year": year,
              "emi_per_month": int(price / random.choice([6, 9, 12, 18, 24]))})
    return p

def gen_mobile(pid, platform):
    brand = random.choice(list(MOBILE_BRANDS.keys()))
    model = random.choice(MOBILE_BRANDS[brand])
    ram = random.choices(MOBILE_RAM, weights=MOBILE_RAM_W)[0]
    storage = random.choices(MOBILE_STORAGE, weights=MOBILE_STORAGE_W)[0]
    color = random.choice(MOBILE_COLORS)
    display = random.choice(MOBILE_DISPLAY)
    screen = round(random.uniform(6.1, 6.9), 1)
    front_cam = random.choice([5, 8, 12, 16, 32, 50])
    rear_cam = random.choice([12, 13, 48, 50, 64, 108, 200])
    battery = random.choice([4000, 4500, 5000, 5500, 6000, 6500, 7000])
    network = random.choices(["5G", "4G"], weights=[65, 35])[0]
    os_type = "iOS" if brand == "Apple" else random.choice(["Android 14", "Android 15", "Android 16"])
    year = random.choices([2024, 2025, 2026], weights=[20, 45, 35])[0]
    price = random_price("mobiles")
    name = (f"{brand} {model} ({color}, {ram}GB RAM, {storage}GB) | "
            f"{rear_cam}MP Camera | {battery}mAh Battery | {network}")
    p = base_product(pid, platform, "electronics", "mobiles", name, brand, price)
    p.update({"color": color, "weight_kg": round(random.uniform(0.158, 0.235), 3),
              "warranty": random_warranty("electronics"),
              "country_of_origin": random.choices(["India", "China", "Vietnam"], weights=[40, 40, 20])[0],
              "operating_system": os_type, "processor_brand": "",
              "ram_gb": ram, "storage_gb": storage, "screen_size_inches": screen,
              "battery_mah": battery, "front_camera_mp": front_cam,
              "rear_camera_mp": rear_cam, "network_type": network,
              "model_year": year,
              "emi_per_month": int(price / random.choice([6, 9, 12, 18]))})
    return p

def gen_headphone(pid, platform):
    brand = random.choice(list(HEADPHONE_BRANDS.keys()))
    model = random.choice(HEADPHONE_BRANDS[brand])
    h_type = random.choices(HEADPHONE_TYPES, weights=HEADPHONE_TYPE_W)[0]
    conn = random.choice(CONNECTIVITY_OPTIONS)
    anc = random.choices(["Yes", "No"], weights=[40, 60])[0]
    mic = random.choices(["Yes", "No"], weights=[80, 20])[0]
    battery = round(random.uniform(5, 60), 0) if "Bluetooth" in conn or "TWS" in h_type else np.nan
    driver = random.choice([6, 8, 10, 13, 40, 50])
    price = random_price("headphones")
    feats = []
    if anc == "Yes": feats.append("Active Noise Cancellation")
    if mic == "Yes": feats.append("Built-in Mic")
    if not np.isnan(battery): feats.append(f"{int(battery)}Hr Battery")
    feat_str = ", ".join(feats) if feats else "Wired Headphone"
    name = f"{brand} {model} {h_type} Headphones | {feat_str}"
    p = base_product(pid, platform, "electronics", "headphones", name, brand, price)
    p.update({"weight_kg": round(random.uniform(0.05, 0.35), 3),
              "warranty": random_warranty("electronics"),
              "country_of_origin": random.choices(["China", "Japan", "Vietnam", "India"], weights=[50, 20, 15, 15])[0],
              "headphone_type": h_type, "connectivity": conn,
              "noise_cancellation": anc, "battery_life_hours": battery})
    return p

def gen_appliance(pid, platform, subcategory):
    brand_map = {"ac": AC_BRANDS, "microwave_ovens": MICROWAVE_BRANDS,
                 "refrigerators": REFRIGERATOR_BRANDS,
                 "washing_machines": WASHING_MACHINE_BRANDS,
                 "water_purifiers": WATER_PURIFIER_BRANDS}
    brand = random.choice(brand_map.get(subcategory, AC_BRANDS))
    price = random_price(subcategory)
    color = random.choice(["White", "Silver", "Grey", "Black", "Blue", "Red"])
    country = random.choices(["India", "China", "Thailand"], weights=[50, 35, 15])[0]
    stars = random.choice(ENERGY_STARS)

    if subcategory == "ac":
        cap = random.choice(AC_CAPACITIES)
        ac_type = random.choice(AC_TYPES)
        feat = random.sample(AC_FEATURES, k=random.randint(2, 4))
        name = f"{brand} {cap} Ton {stars} Star {ac_type} AC ({', '.join(feat)}, {color})"
        watts = random.choice([800, 1000, 1200, 1500, 1800])
        cap_str = f"{cap} Ton"
        inst = "Split" if "Split" in ac_type else "Window"

    elif subcategory == "microwave_ovens":
        cap_l = random.choice(MICROWAVE_CAPACITIES)
        m_type = random.choice(MICROWAVE_TYPES)
        name = f"{brand} {cap_l}L {m_type} Microwave Oven ({color}, Timer, Auto Cook)"
        watts = random.choice([700, 800, 900, 1000, 1200, 1400])
        cap_str = f"{cap_l}L"
        inst = "Countertop"
        stars = np.nan  # microwaves don't have star ratings

    elif subcategory == "refrigerators":
        cap_l = random.choice(FRIDGE_CAPACITIES)
        f_type = random.choice(FRIDGE_TYPES)
        name = f"{brand} {cap_l}L {stars} Star {f_type} Refrigerator ({color}, Frost Free, Smart Inverter)"
        watts = random.choice([80, 100, 130, 150, 200])
        cap_str = f"{cap_l}L"
        inst = "Free Standing"

    elif subcategory == "washing_machines":
        cap_kg = random.choice(WM_CAPACITIES)
        w_type = random.choice(WM_TYPES)
        name = f"{brand} {cap_kg}kg {stars} Star {w_type} Washing Machine ({color}, In-built Heater)"
        watts = random.choice([300, 400, 500, 700, 2000, 2200])
        cap_str = f"{cap_kg}kg"
        inst = w_type

    else:  # water_purifiers
        method = random.choice(WP_METHODS)
        cap_l = random.choice(WP_CAPACITIES)
        name = f"{brand} {method} Water Purifier, {cap_l}L Storage ({color}, TDS Control, Mineral Boost)"
        watts = random.choice([30, 40, 50, 60, 80])
        cap_str = f"{cap_l}L"
        inst = random.choice(["Wall Mount", "Countertop", "Under Sink"])
        stars = np.nan

    p = base_product(pid, platform, "home_appliances", subcategory, name, brand, price)
    p.update({"color": color, "weight_kg": round(random.uniform(5, 75), 1),
              "warranty": random_warranty("home_appliances"),
              "country_of_origin": country,
              "capacity": cap_str, "power_watts": watts,
              "energy_rating_stars": stars, "installation_type": inst,
              "emi_per_month": int(price / random.choice([6, 9, 12, 18]))})
    return p

def gen_fashion(pid, platform, subcategory, gender_code):
    gender = "Men" if gender_code == "m" else ("Women" if gender_code == "f" else "Unisex")
    brands = MEN_FASHION_BRANDS if gender_code == "m" else (
        WOMEN_FASHION_BRANDS if gender_code == "f" else MEN_FASHION_BRANDS + WOMEN_FASHION_BRANDS)
    brand = random.choice(brands)
    color = random.choice(FASHION_COLORS)
    material = random.choice(FASHION_MATERIALS[:12])
    pattern = random.choice(PATTERNS)
    fit = random.choice(FIT_TYPES)
    occasion = random.choice(OCCASIONS)
    price = random_price(subcategory)

    # Subcategory-specific name templates
    sub_map = {
        "mens_tshirts": (f"{brand} {gender}'s {fit} {pattern} T-Shirt - {color}", SIZES_APPAREL),
        "womens_tshirts": (f"{brand} {gender}'s {fit} {pattern} T-Shirt - {color}", SIZES_APPAREL),
        "tshirts": (f"{brand} {gender}'s {fit} {pattern} T-Shirt - {color}", SIZES_APPAREL),
        "mens_jeans": (f"{brand} {gender}'s {fit} Stretchable Denim Jeans - {color}", SIZES_BOTTOM),
        "womens_jeans": (f"{brand} {gender}'s {fit} Stretchable Denim Jeans - {color}", SIZES_BOTTOM),
        "jeans": (f"{brand} {gender}'s {fit} Mid-Rise Denim Jeans - {color}", SIZES_BOTTOM),
        "mens_shoes": (f"{brand} {gender}'s {random.choice(['Running', 'Casual', 'Sports', 'Formal', 'Sneaker'])} Shoes - {color}", SIZES_SHOES),
        "womens_shoes": (f"{brand} {gender}'s {random.choice(['Casual', 'Heels', 'Flats', 'Sneaker', 'Sandals'])} Shoes - {color}", SIZES_SHOES),
        "sneakers": (f"{brand} {gender}'s {random.choice(['Classic', 'Retro', 'Running', 'Lifestyle'])} Sneakers - {color}", SIZES_SHOES),
        "womens_tops": (f"{brand} {gender}'s {fit} {pattern} Top - {color}", SIZES_APPAREL),
        "tops": (f"{brand} {gender}'s {fit} {pattern} Top - {color}", SIZES_APPAREL),
        "shirts": (f"{brand} {gender}'s {fit} {pattern} {random.choice(['Casual', 'Formal', 'Oxford'])} Shirt - {color}", SIZES_APPAREL),
        "backpacks": (f"{brand} {random.randint(20, 45)}L {random.choice(['Laptop', 'Travel', 'Casual', 'Hiking'])} Backpack - {color}", [""]),
        "sandals": (f"{brand} {gender}'s {random.choice(['Casual', 'Comfort', 'Sports', 'Slide'])} Sandals - {color}", SIZES_SHOES),
        "ethnic_kurta": (f"{brand} {gender}'s {pattern} {random.choice(['Cotton', 'Silk', 'Linen'])} Ethnic Kurta - {color}", SIZES_APPAREL),
        "trousers": (f"{brand} {gender}'s {fit} {random.choice(['Chino', 'Formal', 'Casual', 'Cargo'])} Trousers - {color}", SIZES_BOTTOM),
        "kurti_sets": (f"{brand} {gender}'s {pattern} {random.choice(['Cotton', 'Rayon', 'Silk Blend'])} Kurti Set with Dupatta - {color}", SIZES_APPAREL),
        "jewellery": (f"{brand} {gender}'s {random.choice(['Gold-Plated', 'Silver-Toned', 'Oxidized', 'Stone-Studded', 'Pearl'])} {random.choice(['Necklace Set', 'Earrings', 'Bracelet', 'Ring', 'Bangles'])} - {random.choice(['Traditional', 'Contemporary', 'Statement'])}", [""]),
    }

    name_tpl, sizes_pool = sub_map.get(subcategory,
        (f"{brand} {gender}'s {pattern} {subcategory.replace('_', ' ').title()} - {color}", SIZES_APPAREL))

    p = base_product(pid, platform, "fashion" if platform in ["amazon", "flipkart"]
                     else (f"{'mens' if gender_code == 'm' else 'womens'}_fashion"),
                     subcategory, name_tpl, brand, price)
    p.update({"gender": gender, "color": color, "material": material,
              "weight_kg": round(random.uniform(0.1, 1.5), 2),
              "warranty": random_warranty("fashion"),
              "country_of_origin": random.choices(["India", "Bangladesh", "China", "Vietnam"],
                                                  weights=[45, 25, 20, 10])[0],
              "size_available": random.choice(sizes_pool) if sizes_pool[0] else "",
              "pattern": pattern, "fit_type": fit, "occasion": occasion})
    return p

def gen_beauty(pid, subcategory):
    brand_map = {
        "lipstick": MAKEUP_BRANDS, "foundation": MAKEUP_BRANDS,
        "mascara": MAKEUP_BRANDS, "eyeshadow_palette": MAKEUP_BRANDS,
        "compact_powder": MAKEUP_BRANDS, "blush": MAKEUP_BRANDS,
        "face_wash": SKINCARE_BRANDS, "moisturizer": SKINCARE_BRANDS,
        "sunscreen": SKINCARE_BRANDS, "serum": SKINCARE_BRANDS,
        "face_mask": SKINCARE_BRANDS,
        "shampoo": HAIRCARE_BRANDS, "conditioner": HAIRCARE_BRANDS,
        "hair_oil": HAIRCARE_BRANDS, "hair_serum": HAIRCARE_BRANDS,
        "body_wash": BATH_BRANDS, "body_lotion": BATH_BRANDS, "soap": BATH_BRANDS,
        "perfume_men": FRAGRANCE_BRANDS, "perfume_women": FRAGRANCE_BRANDS,
        "deodorant": FRAGRANCE_BRANDS, "body_mist": FRAGRANCE_BRANDS,
    }
    cat_map = {
        "lipstick": "makeup", "foundation": "makeup", "mascara": "makeup",
        "eyeshadow_palette": "makeup", "compact_powder": "makeup", "blush": "makeup",
        "face_wash": "skincare", "moisturizer": "skincare", "sunscreen": "skincare",
        "serum": "skincare", "face_mask": "skincare",
        "shampoo": "haircare", "conditioner": "haircare",
        "hair_oil": "haircare", "hair_serum": "haircare",
        "body_wash": "bath_and_body", "body_lotion": "bath_and_body", "soap": "bath_and_body",
        "perfume_men": "fragrance", "perfume_women": "fragrance",
        "deodorant": "fragrance", "body_mist": "fragrance",
    }
    brand = random.choice(brand_map.get(subcategory, MAKEUP_BRANDS))
    category = cat_map.get(subcategory, "makeup")
    price = random_price(subcategory)
    vol = random.choice(VOLUMES_ML[:8] if subcategory in ["lipstick", "mascara", "serum", "hair_serum"]
                        else VOLUMES_ML)
    shade = ""
    if subcategory in BEAUTY_SHADES:
        shade = random.choice(BEAUTY_SHADES[subcategory])
    skin = random.choice(SKIN_TYPES) if category == "skincare" else ""
    spf_val = random.choice([15, 30, 50, 0, 0]) if subcategory == "sunscreen" else np.nan
    finish = random.choice(FINISH_TYPES) if subcategory in ["foundation", "lipstick", "compact_powder"] else ""
    gender = "Men" if subcategory in ["perfume_men", "deodorant"] else (
        "Women" if subcategory in ["perfume_women", "body_mist"] else "Unisex")

    sub_names = {
        "lipstick": f"{brand} {random.choice(['Absolute', 'Color Sensational', 'Matte', 'Velvet'])} Lipstick - {shade}, {vol}g",
        "foundation": f"{brand} {random.choice(['Fit Me', 'True Match', 'Infallible', 'Radiance'])} Foundation - {shade}, {vol}ml",
        "mascara": f"{brand} {random.choice(['Colossal', 'Lash Sensational', 'Volume', 'Curl'])} Mascara - Black, {vol}ml",
        "eyeshadow_palette": f"{brand} {shade} Eyeshadow Palette - {random.choice([9, 12, 16, 18])} Shades",
        "compact_powder": f"{brand} {random.choice(['Silk', 'Perfect Radiance', 'Matte'])} Compact Powder - {shade}, {random.choice([7, 8, 9, 12])}g",
        "blush": f"{brand} {random.choice(['Shimmer', 'Matte', 'Satin'])} Blush - {shade}, {random.choice([4, 5, 6, 8])}g",
        "face_wash": f"{brand} {random.choice(['Tea Tree', 'Vitamin C', 'Neem', 'Salicylic Acid', 'Charcoal'])} Face Wash, {vol}ml",
        "moisturizer": f"{brand} {random.choice(['Hydra Boost', 'Daily', 'Intense', 'Oil-Free'])} Moisturizer, {vol}ml",
        "sunscreen": f"{brand} SPF {spf_val if not np.isnan(spf_val) and spf_val > 0 else 50} {random.choice(['Ultra Light', 'Matte', 'Aqua', 'Gel'])} Sunscreen, {vol}ml",
        "serum": f"{brand} {random.choice(['Vitamin C', 'Hyaluronic Acid', 'Niacinamide', 'Retinol', 'Alpha Arbutin'])} Face Serum, {vol}ml",
        "face_mask": f"{brand} {random.choice(['Clay', 'Sheet', 'Peel-Off', 'Hydrating', 'Charcoal'])} Face Mask, {vol}{'ml' if vol > 30 else 'g'}",
        "shampoo": f"{brand} {random.choice(['Anti-Dandruff', 'Smooth & Silky', 'Volume', 'Color Protect', 'Anti-Hairfall'])} Shampoo, {vol}ml",
        "conditioner": f"{brand} {random.choice(['Deep Nourish', 'Smooth', 'Repair', 'Moisture Lock'])} Conditioner, {vol}ml",
        "hair_oil": f"{brand} {random.choice(['Coconut', 'Argan', 'Bhringraj', 'Onion', 'Almond'])} Hair Oil, {vol}ml",
        "hair_serum": f"{brand} {random.choice(['Frizz Control', 'Heat Protect', 'Shine', 'Smoothing'])} Hair Serum, {vol}ml",
        "body_wash": f"{brand} {random.choice(['Moisturising', 'Refreshing', 'Exfoliating', 'Nourishing'])} Body Wash, {vol}ml",
        "body_lotion": f"{brand} {random.choice(['Cocoa Butter', 'Aloe Vera', 'Shea Butter', 'Deep Moisture'])} Body Lotion, {vol}ml",
        "soap": f"{brand} {random.choice(['Moisturising', 'Antibacterial', 'Milk & Honey', 'Sandal', 'Charcoal'])} Soap Bar, {random.choice([75, 100, 125, 150])}g",
        "perfume_men": f"{brand} {random.choice(['Eau de Toilette', 'Eau de Parfum', 'Intense', 'Sport'])} for {gender}, {vol}ml",
        "perfume_women": f"{brand} {random.choice(['Eau de Parfum', 'Floral', 'Oriental', 'Fresh'])} for {gender}, {vol}ml",
        "deodorant": f"{brand} {random.choice(['24Hr', 'Sport', 'Fresh', 'Intense', 'Cool'])} Deodorant Body Spray, {random.choice([150, 200, 250])}ml",
        "body_mist": f"{brand} {random.choice(['Floral', 'Fruity', 'Aqua', 'Vanilla', 'Musk'])} Body Mist, {random.choice([100, 150, 200, 250])}ml",
    }

    name = sub_names.get(subcategory, f"{brand} {subcategory.replace('_', ' ').title()}, {vol}ml")
    p = base_product(pid, "nykaa", category, subcategory, name, brand, price)
    p.update({"gender": gender, "warranty": "",
              "country_of_origin": random.choices(["India", "France", "USA", "South Korea", "Japan"],
                                                  weights=[50, 15, 15, 10, 10])[0],
              "skin_type": skin, "shade": shade, "volume_ml": vol,
              "spf": spf_val if subcategory == "sunscreen" else np.nan,
              "finish_type": finish})
    return p

# ============================================================
# 7. REVIEW GENERATOR
# ============================================================

def get_aspect_category(subcategory):
    if subcategory in ["laptops"]: return "laptops"
    if subcategory in ["mobiles"]: return "mobiles"
    if subcategory in ["headphones"]: return "headphones"
    if subcategory in ["ac", "microwave_ovens", "refrigerators",
                       "washing_machines", "water_purifiers"]:
        return "home_appliances"
    if subcategory in PRICE_RANGES and subcategory not in [
        "lipstick", "foundation", "mascara", "eyeshadow_palette",
        "compact_powder", "blush", "face_wash", "moisturizer",
        "sunscreen", "serum", "face_mask", "shampoo", "conditioner",
        "hair_oil", "hair_serum", "body_wash", "body_lotion", "soap",
        "perfume_men", "perfume_women", "deodorant", "body_mist"]:
        return "fashion"
    return "beauty"

def generate_reviews_for_product(product_id, product_rating, subcategory, num_reviews):
    reviews = []
    aspect_cat = get_aspect_category(subcategory)
    pos_aspects = ASPECTS.get(aspect_cat, ASPECTS["fashion"])["positive"]
    neg_aspects = ASPECTS.get(aspect_cat, ASPECTS["fashion"])["negative"]

    for _ in range(num_reviews):
        # Rating distribution influenced by product rating
        r = np.random.normal(product_rating, 0.8)
        rev_rating = max(1, min(5, round(r)))

        if rev_rating >= 4:
            template = random.choice(REVIEW_POSITIVE)
            aspect = random.choice(pos_aspects)
        elif rev_rating == 3:
            template = random.choice(REVIEW_NEUTRAL)
            aspect = random.choice(pos_aspects + neg_aspects)
        else:
            template = random.choice(REVIEW_NEGATIVE)
            aspect = random.choice(neg_aspects)

        review_text = template.format(aspect=aspect)
        title_words = review_text.split(".")
        title = title_words[0].strip()[:80]

        reviews.append({
            "review_id": 0,  # will be assigned later
            "product_id": product_id,
            "reviewer_name": random_reviewer(),
            "review_rating": rev_rating,
            "review_title": title,
            "review_date": random_date(),
            "review_text": review_text,
            "verified_purchase": random.choices(["Yes", "No"], weights=[85, 15])[0],
        })
    return reviews

# ============================================================
# 8. GENERATION PLAN
# ============================================================

# (platform, category_display, subcategory, count, generator_type)
AMAZON_FLIPKART_PLAN = [
    ("electronics", "laptops", 800, "laptop"),
    ("electronics", "mobiles", 800, "mobile"),
    ("electronics", "headphones", 800, "headphone"),
    ("home_appliances", "ac", 700, "appliance"),
    ("home_appliances", "microwave_ovens", 700, "appliance"),
    ("home_appliances", "refrigerators", 700, "appliance"),
    ("home_appliances", "washing_machines", 700, "appliance"),
    ("home_appliances", "water_purifiers", 700, "appliance"),
    ("fashion", "mens_tshirts", 763, "fashion_m"),
    ("fashion", "mens_jeans", 762, "fashion_m"),
    ("fashion", "mens_shoes", 762, "fashion_m"),
    ("fashion", "womens_tops", 763, "fashion_f"),
    ("fashion", "womens_jeans", 762, "fashion_f"),
    ("fashion", "womens_shoes", 762, "fashion_f"),
    ("fashion", "womens_tshirts", 763, "fashion_f"),
    ("fashion", "backpacks", 763, "fashion_u"),
]

AJIO_MYNTRA_PLAN = [
    ("mens_fashion", "backpacks", 750, "fashion_m"),
    ("mens_fashion", "shirts", 750, "fashion_m"),
    ("mens_fashion", "sneakers", 750, "fashion_m"),
    ("mens_fashion", "tshirts", 750, "fashion_m"),
    ("mens_fashion", "sandals", 750, "fashion_m"),
    ("mens_fashion", "ethnic_kurta", 750, "fashion_m"),
    ("mens_fashion", "trousers", 750, "fashion_m"),
    ("mens_fashion", "jeans", 750, "fashion_m"),
    ("womens_fashion", "kurti_sets", 750, "fashion_f"),
    ("womens_fashion", "trousers", 750, "fashion_f"),
    ("womens_fashion", "jeans", 750, "fashion_f"),
    ("womens_fashion", "tops", 750, "fashion_f"),
    ("womens_fashion", "shirts", 750, "fashion_f"),
    ("womens_fashion", "tshirts", 750, "fashion_f"),
    ("womens_fashion", "jewellery", 750, "fashion_f"),
    ("womens_fashion", "sneakers", 750, "fashion_f"),
]

NYKAA_PLAN = [
    ("makeup", "lipstick", 550, "beauty"),
    ("makeup", "foundation", 550, "beauty"),
    ("makeup", "mascara", 450, "beauty"),
    ("makeup", "eyeshadow_palette", 450, "beauty"),
    ("makeup", "compact_powder", 500, "beauty"),
    ("makeup", "blush", 500, "beauty"),
    ("skincare", "face_wash", 500, "beauty"),
    ("skincare", "moisturizer", 500, "beauty"),
    ("skincare", "sunscreen", 500, "beauty"),
    ("skincare", "serum", 500, "beauty"),
    ("skincare", "face_mask", 500, "beauty"),
    ("haircare", "shampoo", 500, "beauty"),
    ("haircare", "conditioner", 500, "beauty"),
    ("haircare", "hair_oil", 500, "beauty"),
    ("haircare", "hair_serum", 500, "beauty"),
    ("bath_and_body", "body_wash", 500, "beauty"),
    ("bath_and_body", "body_lotion", 500, "beauty"),
    ("bath_and_body", "soap", 500, "beauty"),
    ("fragrance", "perfume_men", 750, "beauty"),
    ("fragrance", "perfume_women", 750, "beauty"),
    ("fragrance", "deodorant", 750, "beauty"),
    ("fragrance", "body_mist", 750, "beauty"),
]

# ============================================================
# 9. MAIN — GENERATE ALL DATA
# ============================================================

def main():
    start_time = time.time()

    all_products = []
    all_reviews = []
    product_id = 1
    review_id = 1

    # Build full generation plan
    full_plan = []
    for platform in ["amazon", "flipkart"]:
        for cat, subcat, count, gen_type in AMAZON_FLIPKART_PLAN:
            full_plan.append((platform, cat, subcat, count, gen_type))

    for platform in ["ajio", "myntra"]:
        for cat, subcat, count, gen_type in AJIO_MYNTRA_PLAN:
            full_plan.append((platform, cat, subcat, count, gen_type))

    for cat, subcat, count, gen_type in NYKAA_PLAN:
        full_plan.append(("nykaa", cat, subcat, count, gen_type))

    # Verify total
    total_planned = sum(item[3] for item in full_plan)
    print(f"\n📊 Generation Plan: {total_planned:,} products across {len(full_plan)} subcategories")
    print(f"   Platforms: Amazon, Flipkart, Ajio, Myntra, Nykaa")
    print(f"   Expected reviews: ~{total_planned * 3:,}")
    print()

    # Generate products
    for platform, category, subcategory, count, gen_type in full_plan:
        print(f"  Generating {count:>4} | {platform:>8} | {category:>16} | {subcategory}")

        for _ in range(count):
            # Select generator
            if gen_type == "laptop":
                product = gen_laptop(product_id, platform)
            elif gen_type == "mobile":
                product = gen_mobile(product_id, platform)
            elif gen_type == "headphone":
                product = gen_headphone(product_id, platform)
            elif gen_type == "appliance":
                product = gen_appliance(product_id, platform, subcategory)
            elif gen_type.startswith("fashion"):
                gender_code = gen_type.split("_")[1] if "_" in gen_type else "u"
                product = gen_fashion(product_id, platform, subcategory, gender_code)
            elif gen_type == "beauty":
                product = gen_beauty(product_id, subcategory)
            else:
                continue

            all_products.append(product)

            # Generate reviews (2-5 per product)
            num_rev = random.choices([1, 2, 3, 4, 5], weights=[10, 25, 35, 20, 10])[0]
            reviews = generate_reviews_for_product(
                product_id, product["rating"], subcategory, num_rev)
            for rev in reviews:
                rev["review_id"] = review_id
                rev["platform"] = platform
                review_id += 1
            all_reviews.extend(reviews)

            product_id += 1

    # ============================================================
    # 10. GENERATE PRICE HISTORY (for LSTM model)
    # ============================================================

    print(f"\n📈 Generating price history for LSTM training...")
    price_history = []
    # Sample 2000 products for price history (90 days each)
    sample_pids = random.sample(range(1, product_id), min(2000, product_id - 1))

    pid_price_map = {p["product_id"]: p["price"] for p in all_products}

    for pid in sample_pids:
        base_price = pid_price_map.get(pid, 10000)
        # Generate 90 days of price fluctuation
        current = base_price
        for day in range(90):
            date = (datetime(2026, 4, 27) + timedelta(days=day)).strftime("%Y-%m-%d")
            # Random walk with occasional sale events
            change_pct = np.random.normal(0, 0.015)  # ~1.5% daily variance
            if random.random() < 0.05:  # 5% chance of sale
                change_pct = -random.uniform(0.05, 0.20)  # 5-20% discount
            current = max(int(base_price * 0.6), int(current * (1 + change_pct)))
            current = min(int(base_price * 1.3), current)
            price_history.append({
                "product_id": pid,
                "date": date,
                "price": current,
            })

    print(f"   Generated {len(price_history):,} price history records")

    # ============================================================
    # 11. SAVE TO CSV
    # ============================================================

    print(f"\n💾 Saving CSV files...")

    products_df = pd.DataFrame(all_products)
    reviews_df = pd.DataFrame(all_reviews)
    price_hist_df = pd.DataFrame(price_history)

    products_path = os.path.join(OUTPUT_DIR, "products.csv")
    reviews_path = os.path.join(OUTPUT_DIR, "reviews.csv")
    price_hist_path = os.path.join(OUTPUT_DIR, "price_history.csv")

    products_df.to_csv(products_path, index=False, encoding="utf-8-sig")
    reviews_df.to_csv(reviews_path, index=False, encoding="utf-8-sig")
    price_hist_df.to_csv(price_hist_path, index=False, encoding="utf-8-sig")

    elapsed = time.time() - start_time

    # ============================================================
    # 12. SUMMARY
    # ============================================================

    print(f"\n{'=' * 60}")
    print(f"  ✅ DATA GENERATION COMPLETE!")
    print(f"{'=' * 60}")
    print(f"\n  📦 Products: {len(products_df):,} rows")
    print(f"  💬 Reviews:  {len(reviews_df):,} rows")
    print(f"  📈 Price History: {len(price_hist_df):,} rows")
    print(f"  ⏱  Time: {elapsed:.1f} seconds")
    print(f"\n  📂 Saved to: {OUTPUT_DIR}")
    print(f"     ├── products.csv ({os.path.getsize(products_path) / 1024 / 1024:.1f} MB)")
    print(f"     ├── reviews.csv ({os.path.getsize(reviews_path) / 1024 / 1024:.1f} MB)")
    print(f"     └── price_history.csv ({os.path.getsize(price_hist_path) / 1024 / 1024:.1f} MB)")

    print(f"\n  📊 Platform Distribution:")
    for plat in ["amazon", "flipkart", "ajio", "myntra", "nykaa"]:
        count = len(products_df[products_df["platform"] == plat])
        print(f"     {plat:>10}: {count:>6,} products")

    print(f"\n  📋 Category Distribution:")
    for cat in products_df["category"].unique():
        count = len(products_df[products_df["category"] == cat])
        print(f"     {cat:>20}: {count:>6,} products")

    print(f"\n  ⭐ Rating Distribution:")
    print(f"     Mean: {products_df['rating'].mean():.2f}")
    print(f"     Std:  {products_df['rating'].std():.2f}")

    print(f"\n  💰 Price Range:")
    print(f"     Min:  ₹{products_df['price'].min():,.0f}")
    print(f"     Max:  ₹{products_df['price'].max():,.0f}")
    print(f"     Mean: ₹{products_df['price'].mean():,.0f}")

    print(f"\n{'=' * 60}")
    print(f"  🚀 Ready for Phase 3: Data Engineering!")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
