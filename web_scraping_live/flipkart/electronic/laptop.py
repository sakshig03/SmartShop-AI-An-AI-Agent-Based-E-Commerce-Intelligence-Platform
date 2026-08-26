"""
Flipkart — Laptop Scraper (Electronic)
FIXES:
  1. TEST_LIMIT = 5  → Only 5 products during testing.
     To restore full scraping: comment out the `if count > TEST_LIMIT: break` line.
  2. Login popup: Dismissed automatically before scraping each product.
  3. Reviews: Fetched from the dedicated /product-reviews/ page (not PDP).
     PDP only shows aggregate ratings — individual reviews are on a separate page.
  4. Updated price/name/rating CSS selectors for current Flipkart site.

# ORIGINAL CODE backed up — original selectors:
# name:    soup.find("span", class_="VU-ZEz") or "B_NuCI"
# price:   soup.find("div", class_="Nx9bqj CxhGGd") or "_30jeq3 _16Jk6d"
# rating:  soup.find("div", class_="XQDdHH")
# reviews: soup.find_all("div", class_="EKFha-")  ← empty on PDP
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
import time

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
from config import get_output_dir
OUT_DIR = get_output_dir('flipkart', 'electronic')

# ── TEST MODE ─────────────────────────────────────────────────────────────────
TEST_LIMIT = 5   # Comment out the break below to restore full scraping
# ─────────────────────────────────────────────────────────────────────────────

options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 10)

query = "laptop"

product_data = []
review_data = []
product_id_counter = 0


def safe_text(tag):
    return tag.get_text(strip=True) if tag else ""


def dismiss_login_popup():
    """Dismiss Flipkart login popup if it appears."""
    try:
        close = driver.find_element(By.XPATH,
            "//button[contains(@class,'_2doB4z') or contains(@class,'_2KpZ6l') "
            "or @aria-label='Close' or text()='✕']")
        close.click()
        time.sleep(0.5)
    except Exception:
        pass


def scrape_reviews(product_id, product_link):
    """Visit the Flipkart product-reviews page and extract up to 5 reviews."""
    reviews_collected = []
    try:
        # Build reviews URL from PDP URL
        # PDP:     /product-name/p/ITEMID?...
        # Reviews: /product-name/product-reviews/ITEMID?...
        rev_url = product_link.replace("/p/", "/product-reviews/", 1)
        rev_url = rev_url.split("?")[0]  # remove query params
        driver.get(rev_url)
        time.sleep(3)
        dismiss_login_popup()
        time.sleep(1)

        r_soup = BeautifulSoup(driver.page_source, "lxml")

        # Review containers — try multiple selectors
        containers = r_soup.find_all("div", class_="col EPCmJX")
        if not containers:
            containers = r_soup.find_all("div", class_=lambda c: c and "EPCmJX" in c)
        if not containers:
            containers = r_soup.find_all("div", class_=lambda c: c and "EKFha-" in c)

        for rev in containers:
            reviewer = safe_text(rev.find("p", class_=lambda c: c and "_2sc7ZR" in c and "_2VYNba" not in c))
            if not reviewer:
                reviewer = safe_text(rev.find("p", class_="_2sc7ZR"))
            r_rating = safe_text(rev.find("div", class_=lambda c: c and "XQDdHH" in c))
            r_title  = safe_text(rev.find("p", class_=lambda c: c and "z9E0IG" in c))
            r_body   = rev.find("div", class_=lambda c: c and "ZmyHeo" in c)
            r_text   = r_body.get_text(" ", strip=True) if r_body else ""
            r_date   = safe_text(rev.find("p", class_=lambda c: c and "_2sc7ZR" in c and "_2VYNba" in c))

            if r_title or r_text or reviewer:
                reviews_collected.append({
                    "Product_ID": product_id,
                    "Reviewer": reviewer,
                    "Review_Rating": r_rating,
                    "Review_Title": r_title,
                    "Review_Date": r_date,
                    "Review_Text": r_text
                })

    except Exception as e:
        print(f"    ⚠ Reviews error: {e}")

    if not reviews_collected:
        reviews_collected.append({
            "Product_ID": product_id, "Reviewer": "", "Review_Rating": "",
            "Review_Title": "", "Review_Date": "", "Review_Text": ""
        })
    return reviews_collected


# ── Main Scraping Loop ────────────────────────────────────────────────────────
for page in range(1, 2):

    print(f"\nOpening Search Page {page}")
    driver.get(f"https://www.flipkart.com/search?q={query}&page={page}")
    time.sleep(3)
    dismiss_login_popup()

    soup = BeautifulSoup(driver.page_source, "lxml")

    product_links = []
    anchors = soup.find_all("a", class_="CGtC98")
    if not anchors:
        anchors = soup.find_all("a", class_="s1Q9rs")
    if not anchors:
        anchors = soup.find_all("a", href=lambda h: h and "/p/" in h)

    for a in anchors:
        href = a.get("href", "")
        if href and "/p/" in href:
            full_link = "https://www.flipkart.com" + href if href.startswith("/") else href
            product_links.append(full_link)

    product_links = list(dict.fromkeys(product_links))
    print(f"Products Found: {len(product_links)}")

    for count, link in enumerate(product_links, start=1):
        # ── TEST MODE LIMIT ──────────────────────────────────────────────────
        if count > TEST_LIMIT:
            print(f"  [TEST MODE] Stopping at {TEST_LIMIT} products.")
            break
        # ────────────────────────────────────────────────────────────────────

        print(f"\nOpening Product {count}")

        try:
            driver.get(link)
            time.sleep(3)
            dismiss_login_popup()
            time.sleep(1)

            soup = BeautifulSoup(driver.page_source, "lxml")

            product_id_counter += 1
            product_id = product_id_counter

            # ── Product Name ─────────────────────────────────────────────────
            name = safe_text(soup.find("span", class_="VU-ZEz"))
            if not name:
                name = safe_text(soup.find("h1"))
            if not name:
                name = safe_text(soup.find("span", class_="B_NuCI"))

            # ── Price ────────────────────────────────────────────────────────
            # Current class detected from PDP HTML analysis
            price = ""
            for tag in soup.find_all(attrs={"class": True}):
                txt = tag.get_text(strip=True)
                if txt.startswith("₹") and len(txt) < 15 and not price:
                    price = txt
                    break
            if not price:
                price = safe_text(soup.find("div", class_="Nx9bqj CxhGGd"))
            if not price:
                price = safe_text(soup.find("div", class_="_30jeq3 _16Jk6d"))

            # ── Rating ───────────────────────────────────────────────────────
            rating = ""
            for tag in soup.find_all(attrs={"class": True}):
                txt = tag.get_text(strip=True)
                try:
                    val = float(txt)
                    if 1.0 <= val <= 5.0 and len(txt) <= 4:
                        rating = txt
                        break
                except Exception:
                    pass

            # ── Review Count ─────────────────────────────────────────────────
            no_of_reviews = safe_text(soup.find("span", class_="Wphh3N"))

            # ── Brand ────────────────────────────────────────────────────────
            brand = safe_text(soup.find("span", class_="mEh187"))

            # ── Image ─────────────────────────────────────────────────────────
            img_tag = soup.find("img", class_="DByuf4")
            if not img_tag:
                img_tag = soup.find("img", class_="_396cs4")
            image = img_tag.get("src", "") if img_tag else ""

            # ── Spec Table ────────────────────────────────────────────────────
            operating_system = ""
            screen_size      = ""
            model_name       = ""
            processor_brand  = ""
            processor_type   = ""
            ram              = ""
            hard_drive_size  = ""
            graphics_card    = ""
            battery_life     = ""
            weight           = ""
            warranty         = ""

            spec_rows = soup.find_all("tr", class_="_1s_Smc")
            if not spec_rows:
                spec_rows = soup.find_all("tr")

            for row in spec_rows:
                cols = row.find_all("td")
                if len(cols) >= 2:
                    key   = cols[0].get_text(strip=True)
                    value = cols[1].get_text(" ", strip=True)
                elif len(cols) == 1:
                    th = row.find("th")
                    if not th:
                        continue
                    key   = safe_text(th)
                    value = cols[0].get_text(" ", strip=True)
                else:
                    continue

                if "Operating System" in key:
                    operating_system = value
                elif "Screen Size" in key or "Display Size" in key:
                    screen_size = value
                elif "Model" in key and "Name" in key:
                    model_name = value
                elif "Processor Brand" in key or "Processor Name" in key:
                    processor_brand = value
                elif "Processor Type" in key or "Processor Generation" in key:
                    processor_type = value
                elif "RAM" in key:
                    ram = value
                elif "Hard Disk" in key or "SSD" in key or "Storage" in key:
                    hard_drive_size = value
                elif "Graphics" in key:
                    graphics_card = value
                elif "Battery" in key and "Life" in key:
                    battery_life = value
                elif "Weight" in key:
                    weight = value
                elif "Warranty" in key:
                    warranty = value

            product_data.append({
                "Product_ID":        product_id,
                "Name":              name,
                "Brand":             brand,
                "Price":             price,
                "Rating":            rating,
                "No_of_Reviews":     no_of_reviews,
                "Operating_System":  operating_system,
                "Screen_Size":       screen_size,
                "Model_Name":        model_name,
                "Processor_Brand":   processor_brand,
                "Processor_Type":    processor_type,
                "RAM":               ram,
                "Hard_Drive_Size":   hard_drive_size,
                "Graphics_Card":     graphics_card,
                "Battery_Life":      battery_life,
                "Weight":            weight,
                "Warranty":          warranty,
                "Image":             image,
                "Link":              link
            })

            # ── Scrape Reviews from /product-reviews/ page ───────────────────
            for rev in scrape_reviews(product_id, link):
                review_data.append(rev)

        except Exception as e:
            print("Error:", e)

driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

products_df.to_csv(os.path.join(OUT_DIR, "flipkart_laptop_products.csv"), index=False, encoding="utf-8-sig")
reviews_df.to_csv(os.path.join(OUT_DIR, "flipkart_laptop_reviews.csv"),   index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print("Total Products:", len(products_df))
print("Total Reviews:", len(reviews_df))
print("\nProducts sample:")
print(products_df.head())
print("\nReviews sample:")
print(reviews_df.head())
