"""
Amazon India — Laptop Scraper
Real-time data: Selenium (Chrome) + BeautifulSoup
Output: data/amazon/electronic/amazon_laptop_products.csv
        data/amazon/electronic/amazon_laptop_reviews.csv
"""

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from config import get_output_dir

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
import time

# ── Chrome setup ──────────────────────────────────────────────────────────────
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(options=options)
wait   = WebDriverWait(driver, 15)

# ── Config ────────────────────────────────────────────────────────────────────
query       = "laptop"
PAGES = 1                                      # search pages to scrape
OUT_DIR     = get_output_dir("amazon", "electronic") # → data/amazon/electronic/

# ── Storage ───────────────────────────────────────────────────────────────────
product_data       = []
review_data        = []
product_id_counter = 0

# ── Helper ────────────────────────────────────────────────────────────────────
def safe_text(tag):
    return tag.get_text(strip=True) if tag else ""

def wait_for_page(keyword="productTitle", timeout=15):
    """Wait until a known product-page element appears in the DOM."""
    try:
        wait.until(EC.presence_of_element_located((By.ID, keyword)))
    except TimeoutException:
        pass  # page may not have that element; continue anyway

# ── Search pages ──────────────────────────────────────────────────────────────
for page in range(1, PAGES + 1):

    print(f"\n── Search Page {page} ──────────────────")

    driver.get(f"https://www.amazon.in/s?k={query}&page={page}")

    # Wait for search results to load
    try:
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "a.a-link-normal.s-no-outline")
        ))
    except TimeoutException:
        print("  Timeout waiting for search results – skipping page")
        continue

    products = driver.find_elements(By.CSS_SELECTOR, "a.a-link-normal.s-no-outline")
    links = list(dict.fromkeys(
        p.get_attribute("href") for p in products if p.get_attribute("href")
    ))
    print(f"  Products found: {len(links)}")

    # ── Product pages ─────────────────────────────────────────────────────────
    for count, link in enumerate(links, start=1):

        print(f"\n  [{count}/{len(links)}] Opening product...")

        try:
            driver.get(link)

            # Wait for product title to appear (real-time load confirmation)
            try:
                wait.until(EC.presence_of_element_located((By.ID, "productTitle")))
            except TimeoutException:
                print("    Timeout – page may be loading slowly, parsing anyway")

            time.sleep(1)  # short extra wait for JS-rendered price/specs

            soup = BeautifulSoup(driver.page_source, "lxml")

            product_id_counter += 1
            product_id = product_id_counter

            # ── Common fields ─────────────────────────────────────────────────
            name = safe_text(soup.find("span", id="productTitle"))

            # Overall star rating (e.g. "4.3 out of 5 stars")
            rating_tag = soup.find("span", class_="a-icon-alt")
            rating = safe_text(rating_tag)

            # Price (whole number part)
            price = safe_text(soup.find("span", class_="a-price-whole"))

            # Brand from the "Visit the XYZ Store" breadcrumb
            brand = safe_text(soup.find("span", class_="a-size-base po-break-word"))

            # Number of customer ratings
            no_of_reviews = safe_text(soup.find("span", id="acrCustomerReviewText"))

            # Bought in past month social proof
            bought_past_month = ""
            bpm_els = driver.find_elements(By.ID, "social-proofing-faceout-title-tk_bought")
            if bpm_els:
                bought_past_month = bpm_els[0].text.strip()

            # EMI
            emi = ""
            emi_tag = soup.find("b", string="EMI")
            if emi_tag:
                emi = emi_tag.parent.get_text(" ", strip=True)

            # Warranty (from XPATH link that contains 'Warranty')
            warranty = ""
            try:
                w_el = driver.find_element(By.XPATH, "//a[contains(text(),'Warranty')]")
                warranty = w_el.text.strip()
            except NoSuchElementException:
                pass

            # Main product image
            img = soup.find("img", id="landingImage")
            image = img.get("src", "") if img else ""

            # ── Spec table (key → value) ──────────────────────────────────────
            # FIX: initialise ALL spec fields BEFORE the loop so they are always defined
            operating_system  = ""
            screen_size       = ""
            model_name        = ""
            country           = ""
            model_year        = ""
            harddrive_size    = ""
            processor_brand   = ""
            processor_type    = ""   # was "Processor_Type" → NameError if row not found
            ram               = ""
            battery_life      = ""   # was "Battery_Life" → NameError if row not found
            graphics          = ""

            for row in soup.find_all("tr"):
                th = row.find("th")
                td = row.find("td")
                if not th or not td:
                    continue
                key   = th.get_text(strip=True)
                value = td.get_text(" ", strip=True)

                if key == "Operating System":
                    operating_system = value
                elif key == "Screen Size":
                    screen_size = value
                elif key == "Model Name":
                    model_name = value
                elif key == "Country of Origin":
                    country = value
                elif key == "Model Year":
                    model_year = value
                elif key == "Hard Drive Size":
                    harddrive_size = value
                elif key == "Processor Brand":
                    processor_brand = value
                elif key == "Processor Type":
                    processor_type = value    # fixed: consistent lowercase name
                elif key in ("RAM Memory Installed", "RAM"):
                    ram = value
                elif key == "Battery Life":
                    battery_life = value       # fixed: consistent lowercase name
                elif "Graphics" in key:
                    graphics = value

            # ── Append product row ────────────────────────────────────────────
            product_data.append({
                "Product_ID":        product_id,
                "Name":              name,
                "Brand":             brand,
                "Rating":            rating,
                "Price":             price,
                "No_of_Reviews":     no_of_reviews,
                "Bought_Past_Month": bought_past_month,
                "EMI":               emi,
                "Warranty":          warranty,
                "Operating_System":  operating_system,
                "Screen_Size":       screen_size,
                "Model_Name":        model_name,
                "Country_of_Origin": country,
                "Model_Year":        model_year,
                "Hard_Drive_Size":   harddrive_size,
                "Processor_Brand":   processor_brand,
                "Processor_Type":    processor_type,
                "RAM":               ram,
                "Battery_Life":      battery_life,
                "Graphics":          graphics,
                "Image":             image,
                "Link":              link,
            })

            # ── Reviews ──────────────────────────────────────────────────────
            reviews = soup.find_all("div", {"data-hook": "review"})

            if not reviews:
                review_data.append({
                    "Product_ID":    product_id,
                    "Reviewer":      "",
                    "Review_Rating": "",
                    "Review_Title":  "",
                    "Review_Date":   "",
                    "Review_Text":   "",
                })
            else:
                for review in reviews:
                    reviewer = review.find("span", class_="a-profile-name")
                    star     = review.find("i", {"data-hook": "review-star-rating"}) or \
                               review.find("i", {"data-hook": "cmps-review-star-rating"})
                    title    = review.find(attrs={"data-hook": "reviewTitle"})
                    date     = review.find("span", {"data-hook": "review-date"})
                    body     = review.find(attrs={"data-hook": "reviewRichContentContainer"}) or \
                               review.find("span", {"data-hook": "review-body"})
                    r_text   = body.get_text(" ", strip=True) if body else ""

                    review_data.append({
                        "Product_ID":    product_id,
                        "Reviewer":      safe_text(reviewer),
                        "Review_Rating": safe_text(star),
                        "Review_Title":  safe_text(title),
                        "Review_Date":   safe_text(date),
                        "Review_Text":   r_text,
                    })

        except Exception as e:
            print(f"    ⚠ Error: {e}")

driver.quit()

# ── Save CSVs to centralized data/ folder ─────────────────────────────────────
products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

p_path = os.path.join(OUT_DIR, "amazon_laptop_products.csv")
r_path = os.path.join(OUT_DIR, "amazon_laptop_reviews.csv")

products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}  → {p_path}")
print(f"   Reviews  : {len(reviews_df)}  → {r_path}")
print("\nProducts sample:")
print(products_df.head())
print("\nReviews sample:")
print(reviews_df.head())