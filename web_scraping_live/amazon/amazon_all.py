"""
============================================================
  AMAZON INDIA — ALL CATEGORIES SCRAPER
  Supports: Electronics, Fashion, Home Appliances
============================================================

USAGE:
  python amazon_all.py

Select a category when prompted. The scraper will:
  1. Scrape product details + reviews from Amazon.in
  2. Save two CSVs to: data/amazon/<subcategory>/
============================================================
"""

import os, sys
# Allow importing config.py from the project root (web scriping/)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import get_output_dir

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
import time
import sys

# ============================================================
# CATEGORY CONFIGURATION
# Each entry: "display name" -> (search_query, field_extractor_key)
# ============================================================

CATEGORIES = {
    # Electronics
    "1":  ("Laptop",             "laptop",           "electronics"),
    "2":  ("Mobile",             "smartphone",       "electronics"),
    "3":  ("Headphones",         "headphones",       "electronics"),
    # Fashion - Men
    "4":  ("Mens Jeans",         "jeans+for+men",    "mens_jeans"),
    "5":  ("Mens T-Shirts",      "mens+tshirts",     "mens_tshirts"),
    "6":  ("Mens Shoes",         "mens+shoes",       "mens_shoes"),
    # Fashion - Women
    "7":  ("Womens Jeans",       "jeans+for+women",  "womens_jeans"),
    "8":  ("Womens T-Shirts",    "womens+tshirts",   "womens_tshirts"),
    "9":  ("Womens Shoes",       "womens+shoes",     "womens_shoes"),
    "10": ("Womens Tops",        "womens+tops",      "womens_tops"),
    "11": ("Backpacks",          "backpacks",        "backpacks"),
    # Home Appliances
    "12": ("Air Conditioner",    "air+conditioner",  "home_appliance"),
    "13": ("Refrigerator",       "refrigerator",     "home_appliance"),
    "14": ("Washing Machine",    "washing+machine",  "home_appliance"),
    "15": ("Microwave Oven",     "microwave+oven",   "home_appliance"),
    "16": ("Water Purifier",     "water+purifier",   "home_appliance"),
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_text(tag):
    """Return stripped text of a BeautifulSoup tag, or empty string."""
    return tag.get_text(strip=True) if tag else ""


def make_driver():
    """Create a Chrome driver with anti-bot detection options."""
    opts = webdriver.ChromeOptions()
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    return webdriver.Chrome(options=opts)


def get_table_specs(soup):
    """Extract key-value pairs from Amazon spec table rows."""
    specs = {}
    for row in soup.find_all("tr"):
        th = row.find("th")
        td = row.find("td")
        if th and td:
            specs[th.get_text(strip=True)] = td.get_text(" ", strip=True)
    return specs


def wait_for_product(driver_obj, timeout=15):
    """Wait until the product title element is present."""
    try:
        WebDriverWait(driver_obj, timeout).until(
            EC.presence_of_element_located((By.ID, "productTitle"))
        )
    except TimeoutException:
        pass  # parse anyway


def extract_electronics(soup, driver, specs):
    """Extract electronics-specific fields (laptop / mobile / headphones)."""
    return {
        "Operating_System":  specs.get("Operating System", ""),
        "Screen_Size":       specs.get("Screen Size", specs.get("Display Size", "")),
        "Model_Name":        specs.get("Model Name", ""),
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Model_Year":        specs.get("Model Year", ""),
        "Hard_Drive_Size":   specs.get("Hard Drive Size", specs.get("Internal Storage", "")),
        "Processor_Brand":   specs.get("Processor Brand", specs.get("Processor", "")),
        "Processor_Type":    specs.get("Processor Type", ""),
        "RAM":               specs.get("RAM Memory Installed", specs.get("RAM", "")),
        "Battery_Life":      specs.get("Battery Life", specs.get("Battery", "")),
        "Connectivity":      specs.get("Wireless Communication Technologies", specs.get("Connectivity", "")),
        "Graphics":          specs.get("Graphics Coprocessor", ""),
    }


def extract_mens_jeans(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Colour":            specs.get("Colour", ""),
        "Material_Type":     specs.get("Material type", specs.get("Fabric", "")),
        "Length":            specs.get("Length", ""),
        "Rise_Style":        specs.get("Rise Style", ""),
        "Leg_Style":         specs.get("Leg Style", ""),
        "Pattern":           specs.get("Pattern", ""),
        "Brand_Name":        specs.get("Brand Name", ""),
        "Fit":               specs.get("Fit Type", specs.get("Fit", "")),
    }


def extract_womens_jeans(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Colour":            specs.get("Colour", ""),
        "Material_Type":     specs.get("Material type", specs.get("Fabric", "")),
        "Length":            specs.get("Length", ""),
        "Rise_Style":        specs.get("Rise Style", ""),
        "Leg_Style":         specs.get("Leg Style", ""),
        "Pattern":           specs.get("Pattern", ""),
        "Fit":               specs.get("Fit Type", specs.get("Fit", "")),
    }


def extract_mens_tshirts(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Colour":            specs.get("Colour", ""),
        "Fabric":            specs.get("Fabric Type", specs.get("Material type", "")),
        "Fit":               specs.get("Fit Type", specs.get("Fit", "")),
        "Sleeve":            specs.get("Sleeve Type", ""),
        "Neck":              specs.get("Neck Style", ""),
        "Pattern":           specs.get("Pattern", ""),
        "Occasion":          specs.get("Occasion", ""),
    }


def extract_womens_tshirts(soup, driver, specs):
    return extract_mens_tshirts(soup, driver, specs)


def extract_mens_shoes(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Colour":            specs.get("Colour", ""),
        "Material":          specs.get("Material", specs.get("Outer Material", "")),
        "Sole":              specs.get("Sole Material", ""),
        "Closure":           specs.get("Closure Type", ""),
        "Shoe_Width":        specs.get("Shoe Width", ""),
        "Occasion":          specs.get("Occasion", ""),
    }


def extract_womens_shoes(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Colour":            specs.get("Colour", ""),
        "Material":          specs.get("Material", specs.get("Outer Material", "")),
        "Heel_Type":         specs.get("Heel Type", ""),
        "Closure":           specs.get("Closure Type", ""),
        "Occasion":          specs.get("Occasion", ""),
    }


def extract_womens_tops(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Colour":            specs.get("Colour", ""),
        "Fabric":            specs.get("Fabric Type", specs.get("Material type", "")),
        "Fit":               specs.get("Fit Type", specs.get("Fit", "")),
        "Sleeve":            specs.get("Sleeve Type", ""),
        "Neck":              specs.get("Neck Style", ""),
        "Pattern":           specs.get("Pattern", ""),
    }


def extract_backpacks(soup, driver, specs):
    return {
        "Country_of_Origin":    specs.get("Country of Origin", ""),
        "Colour":               specs.get("Colour", ""),
        "Material":             specs.get("Material", ""),
        "Capacity":             specs.get("Capacity", specs.get("Total Capacity", "")),
        "No_of_Compartments":   specs.get("Number of Compartments", ""),
        "Closure":              specs.get("Closure Type", ""),
        "Water_Resistant":      specs.get("Special Feature", ""),
    }


def extract_home_appliance(soup, driver, specs):
    return {
        "Country_of_Origin": specs.get("Country of Origin", ""),
        "Model_Name":        specs.get("Model Name", ""),
        "Model_Year":        specs.get("Model Year", ""),
        "Capacity":          specs.get("Capacity", specs.get("Storage Capacity", "")),
        "Energy_Rating":     specs.get("Energy Efficiency", specs.get("Energy Rating", "")),
        "Color":             specs.get("Colour", ""),
        "Wattage":           specs.get("Wattage", specs.get("Power Source", "")),
        "Special_Feature":   specs.get("Special Feature", ""),
        "Installation":      specs.get("Installation Type", ""),
        "Compressor":        specs.get("Compressor Type", ""),
    }


# Map category key → extractor function
EXTRACTORS = {
    "electronics":   extract_electronics,
    "mens_jeans":    extract_mens_jeans,
    "womens_jeans":  extract_womens_jeans,
    "mens_tshirts":  extract_mens_tshirts,
    "womens_tshirts":extract_womens_tshirts,
    "mens_shoes":    extract_mens_shoes,
    "womens_shoes":  extract_womens_shoes,
    "womens_tops":   extract_womens_tops,
    "backpacks":     extract_backpacks,
    "home_appliance":extract_home_appliance,
}


# ============================================================
# COMMON PRODUCT FIELDS (all categories)
# ============================================================

def extract_common_fields(soup, driver):
    """Fields shared across all categories."""
    def safe_text(tag):
        return tag.get_text(strip=True) if tag else ""

    name = safe_text(soup.find("span", id="productTitle"))

    # Overall star rating — use the aria-label text (e.g. "4.3 out of 5 stars")
    rating_tag = soup.find("span", class_="a-icon-alt")
    rating = safe_text(rating_tag)

    price = safe_text(soup.find("span", class_="a-price-whole"))

    brand = safe_text(soup.find("span", class_="a-size-base po-break-word"))

    no_of_reviews = safe_text(soup.find("span", id="acrCustomerReviewText"))

    # Bought in past month
    bought_past_month = ""
    try:
        elements = driver.find_elements(By.ID, "social-proofing-faceout-title-tk_bought")
        if elements:
            bought_past_month = elements[0].text
    except Exception:
        pass

    # EMI
    emi = ""
    emi_tag = soup.find("b", string="EMI")
    if emi_tag:
        emi = emi_tag.parent.get_text(" ", strip=True)

    # Warranty
    warranty = ""
    try:
        w_el = driver.find_element(By.XPATH, "//a[contains(text(),'Warranty')]")
        warranty = w_el.text.strip()
    except NoSuchElementException:
        pass

    # Image
    img = soup.find("img", id="landingImage")
    image = img.get("src") if img else ""

    return {
        "Name":             name,
        "Brand":            brand,
        "Rating":           rating,
        "Price":            price,
        "No_of_Reviews":    no_of_reviews,
        "Bought_Past_Month":bought_past_month,
        "EMI":              emi,
        "Warranty":         warranty,
        "Image":            image,
    }


# ============================================================
# REVIEW EXTRACTOR (same for all categories)
# ============================================================

def extract_reviews(soup, product_id):
    """Extract reviews from Amazon product page."""
    def safe_text(tag):
        return tag.get_text(strip=True) if tag else ""

    reviews = soup.find_all("div", {"data-hook": "review"})

    review_rows = []

    if not reviews:
        review_rows.append({
            "Product_ID": product_id,
            "Reviewer": "",
            "Review_Rating": "",
            "Review_Title": "",
            "Review_Date": "",
            "Review_Text": ""
        })
    else:
        for review in reviews:
            reviewer = review.find("span", class_="a-profile-name")
            star = review.find("i", {"data-hook": "review-star-rating"})
            if not star:
                star = review.find("i", {"data-hook": "cmps-review-star-rating"})
            title = review.find(attrs={"data-hook": "reviewTitle"})
            date = review.find("span", {"data-hook": "review-date"})
            body = review.find(attrs={"data-hook": "reviewRichContentContainer"})
            review_text = body.get_text(" ", strip=True) if body else safe_text(
                review.find("span", {"data-hook": "review-body"})
            )

            review_rows.append({
                "Product_ID":   product_id,
                "Reviewer":     safe_text(reviewer),
                "Review_Rating":safe_text(star),
                "Review_Title": safe_text(title),
                "Review_Date":  safe_text(date),
                "Review_Text":  review_text
            })

    return review_rows


# ============================================================
# MAIN SCRAPER
# ============================================================

def show_menu():
    print("\n" + "=" * 55)
    print("  AMAZON INDIA — ALL CATEGORIES SCRAPER")
    print("=" * 55)
    print("\n  ELECTRONICS:")
    print("    1  → Laptop")
    print("    2  → Mobile / Smartphone")
    print("    3  → Headphones")
    print("\n  FASHION — MEN:")
    print("    4  → Mens Jeans")
    print("    5  → Mens T-Shirts")
    print("    6  → Mens Shoes")
    print("\n  FASHION — WOMEN:")
    print("    7  → Womens Jeans")
    print("    8  → Womens T-Shirts")
    print("    9  → Womens Shoes")
    print("    10 → Womens Tops")
    print("    11 → Backpacks")
    print("\n  HOME APPLIANCES:")
    print("    12 → Air Conditioner")
    print("    13 → Refrigerator")
    print("    14 → Washing Machine")
    print("    15 → Microwave Oven")
    print("    16 → Water Purifier")
    print("\n  0  → Scrape ALL categories (runs one by one)")
    print("=" * 55)


def scrape_category(choice_key, pages=9):
    display_name, query, extractor_key = CATEGORIES[choice_key]
    extractor_fn = EXTRACTORS[extractor_key]
    csv_prefix = display_name.lower().replace(" ", "_").replace("/", "_")

    # Determine output subfolder
    if extractor_key == "electronics":
        out_dir = get_output_dir("amazon", "electronic")
    elif extractor_key in ("home_appliance",):
        out_dir = get_output_dir("amazon", "home_appliances")
    else:
        out_dir = get_output_dir("amazon", "fashion")

    print(f"\n{'='*55}")
    print(f"  Scraping : {display_name}")
    print(f"  Query    : {query}  |  Pages: {pages}")
    print(f"  Output   : {out_dir}")
    print(f"{'='*55}\n")

    driver = make_driver()

    product_data = []
    review_data  = []
    product_id_counter = 0

    for page in range(1, pages + 1):

        print(f"\nOpening Search Page {page}")
        driver.get(f"https://www.amazon.in/s?k={query}&page={page}")

        # Wait for search results to load (real-time)
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "a.a-link-normal.s-no-outline")
                )
            )
        except TimeoutException:
            print("  Timeout – skipping page")
            continue

        # Collect product links from search results
        products = driver.find_elements(By.CSS_SELECTOR, "a.a-link-normal.s-no-outline")
        links = list(dict.fromkeys([
            p.get_attribute("href")
            for p in products
            if p.get_attribute("href")
        ]))

        print(f"Products Found: {len(links)}")

        for count, link in enumerate(links, start=1):

            print(f"\n  Opening Product {count}: {link[:60]}...")

            try:
                driver.get(link)

                # Wait for product title — confirms page loaded real data
                wait_for_product(driver)
                time.sleep(1)  # small buffer for JS-rendered price/specs

                soup = BeautifulSoup(driver.page_source, "lxml")

                product_id_counter += 1
                product_id = product_id_counter

                # Common fields
                common = extract_common_fields(soup, driver)

                # Category-specific spec fields
                specs = get_table_specs(soup)
                category_fields = extractor_fn(soup, driver, specs)

                # Merge into one product row
                product_row = {"Product_ID": product_id}
                product_row.update(common)
                product_row.update(category_fields)
                product_row["Link"] = link

                product_data.append(product_row)

                # Reviews
                review_data.extend(extract_reviews(soup, product_id))

            except Exception as e:
                print(f"  Error on product {count}: {e}")

    driver.quit()

    # Save CSVs to centralized data/ folder
    products_df = pd.DataFrame(product_data)
    reviews_df  = pd.DataFrame(review_data)

    p_path = os.path.join(out_dir, f"amazon_{csv_prefix}_products.csv")
    r_path = os.path.join(out_dir, f"amazon_{csv_prefix}_reviews.csv")

    products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
    reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

    print(f"\n{'='*55}")
    print(f"  ✅ {display_name} Scraping Completed!")
    print(f"  Products : {len(products_df)}")
    print(f"  Reviews  : {len(reviews_df)}")
    print(f"  Saved    : {p_path}")
    print(f"           : {r_path}")
    print(f"{'='*55}\n")

    return products_df, reviews_df


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    show_menu()

    choice = input("\nEnter category number (or 0 for ALL): ").strip()

    # How many pages to scrape
    try:
        pages_input = input("How many pages to scrape per category? [default: 9]: ").strip()
        pages = int(pages_input) if pages_input else 9
    except ValueError:
        pages = 9

    if choice == "0":
        # Scrape ALL categories one by one
        print("\n⚠  You selected ALL categories. This will take a long time.")
        confirm = input("Are you sure? (yes/no): ").strip().lower()
        if confirm == "yes":
            for key in CATEGORIES:
                scrape_category(key, pages=pages)
            print("\n✅ ALL CATEGORIES SCRAPED SUCCESSFULLY!")
        else:
            print("Cancelled.")
            sys.exit(0)

    elif choice in CATEGORIES:
        scrape_category(choice, pages=pages)

    else:
        print(f"Invalid choice '{choice}'. Please run again and select a valid number.")
        sys.exit(1)
