"""
Nykaa Fashion — Womens Shoes Scraper
Real-time data: Selenium + BeautifulSoup
URL: https://www.nykaafashion.com/catalogsearch/result/?q=women+shoes&page={page}
Output: data/nykaa/fashion/nykaa_womens_shoes_products.csv
        data/nykaa/fashion/nykaa_womens_shoes_reviews.csv
"""

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from config import get_output_dir

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
import time

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(options=options)
wait   = WebDriverWait(driver, 15)

query   = "women+shoes"
PAGES = 1
TEST_LIMIT = 5   # Comment out the `if count > TEST_LIMIT: break` to restore full scraping
OUT_DIR = get_output_dir("nykaa", "fashion")

product_data       = []
review_data        = []
product_id_counter = 0


def safe_text(tag):
    return tag.get_text(strip=True) if tag else ""


for page in range(1, PAGES + 1):

    print(f"\n── Search Page {page} ──────────────────")
    driver.get(f"https://www.nykaafashion.com/catalogsearch/result/?q={query}&page={page}")

    try:
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "a[href*='/p/']")
        ))
    except TimeoutException:
        print("  Timeout – skipping page")
        continue

    time.sleep(2)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "lxml")

    product_links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/p/" in href:
            full = "https://www.nykaafashion.com" + href if href.startswith("/") else href
            product_links.append(full)

    product_links = list(dict.fromkeys(product_links))
    print(f"  Products found: {len(product_links)}")

    for count, link in enumerate(product_links, start=1):

        print(f"\n  [{count}/{len(product_links)}] Opening product...")

        # TEST MODE
        if count > TEST_LIMIT:
            print(f"  [TEST MODE] Stopping at {TEST_LIMIT} products.")
            break

        try:
            driver.get(link)

            try:
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
            except TimeoutException:
                pass

            time.sleep(2)
            driver.execute_script("window.scrollTo(0, 600);")
            time.sleep(1)

            soup = BeautifulSoup(driver.page_source, "lxml")

            product_id_counter += 1
            product_id = product_id_counter

            # ── Common fields ─────────────────────────────────────────────────
            name     = safe_text(soup.find("h1"))
            brand    = safe_text(soup.find("p", class_=lambda c: c and "brand" in c.lower())) or \
                       safe_text(soup.find("a", class_=lambda c: c and "brand" in c.lower()))
            price    = safe_text(soup.find("span", class_=lambda c: c and "price" in c.lower()))
            mrp      = safe_text(soup.find("span", class_=lambda c: c and "mrp" in c.lower()))
            discount = safe_text(soup.find("span", class_=lambda c: c and "discount" in c.lower()))
            rating   = safe_text(soup.find("span", class_=lambda c: c and "rating" in c.lower()))
            no_of_reviews = safe_text(soup.find("span", class_=lambda c: c and "review" in c.lower()))

            img_tag = soup.find("img", class_=lambda c: c and "product" in c.lower())
            if not img_tag:
                img_tag = soup.find("img", src=lambda s: s and "nykaa" in s)
            image = img_tag.get("src", "") if img_tag else ""

            # ── Shoes spec fields ─────────────────────────────────────────────
            color          = ""
            outer_material = ""
            sole_material  = ""
            closure_type   = ""
            heel_type      = ""
            shoe_type      = ""
            country        = ""

            for item in soup.find_all("li"):
                text = item.get_text(" ", strip=True)
                if ":" in text:
                    parts = text.split(":", 1)
                    key   = parts[0].strip().lower()
                    val   = parts[1].strip()

                    if "color" in key or "colour" in key:
                        color = val
                    elif "material" in key or "upper" in key:
                        outer_material = val
                    elif "sole" in key:
                        sole_material = val
                    elif "closure" in key:
                        closure_type = val
                    elif "heel" in key:
                        heel_type = val
                    elif "type" in key or "shoe" in key:
                        shoe_type = val
                    elif "country" in key:
                        country = val

            product_data.append({
                "Product_ID":        product_id,
                "Name":              name,
                "Brand":             brand,
                "Price":             price,
                "MRP":               mrp,
                "Discount":          discount,
                "Rating":            rating,
                "No_of_Reviews":     no_of_reviews,
                "Color":             color,
                "Outer_Material":    outer_material,
                "Sole_Material":     sole_material,
                "Closure_Type":      closure_type,
                "Heel_Type":         heel_type,
                "Shoe_Type":         shoe_type,
                "Country_of_Origin": country,
                "Image":             image,
                "Link":              link,
            })


            # ── Reviews ─────────────────────────────────────────────────────
            # Scroll deep to trigger lazy-loaded review section
            driver.execute_script('window.scrollTo(0, 3000);')
            time.sleep(2)
            soup = BeautifulSoup(driver.page_source, 'lxml')

            review_containers = []
            for rev_class in [
                lambda c: c and 'ReviewCard' in c,
                lambda c: c and 'review-card' in c.lower(),
                lambda c: c and 'UserReview' in c,
                lambda c: c and 'user-review' in c.lower(),
                lambda c: c and 'ProductReview' in c,
            ]:
                review_containers = soup.find_all('div', class_=rev_class)
                if review_containers:
                    break

            if not review_containers:
                candidates = []
                for d in soup.find_all('div'):
                    text = d.get_text(strip=True)
                    child_count = len(d.find_all(['p', 'span']))
                    if child_count >= 2 and 30 < len(text) < 600:
                        cls_str = ' '.join(d.get('class', []))
                        if any(x in cls_str.lower() for x in ['review', 'rating', 'customer', 'user']):
                            candidates.append(d)
                review_containers = candidates[:10]

            if not review_containers:
                review_data.append({
                    'Product_ID': product_id, 'Reviewer': '',
                    'Review_Rating': '', 'Review_Title': '', 'Review_Text': '',
                })
            else:
                added = False
                for rc in review_containers:
                    reviewer = (
                        safe_text(rc.find('span', class_=lambda c: c and ('author' in c.lower() or 'name' in c.lower()) if c else False)) or
                        safe_text(rc.find('p', class_=lambda c: c and 'author' in c.lower() if c else False))
                    )
                    r_rating = (
                        safe_text(rc.find('span', class_=lambda c: c and 'rating' in c.lower() if c else False)) or
                        safe_text(rc.find('div', class_=lambda c: c and 'rating' in c.lower() if c else False))
                    )
                    r_title = (
                        safe_text(rc.find('p', class_=lambda c: c and 'title' in c.lower() if c else False)) or
                        safe_text(rc.find('h4'))
                    )
                    r_text = (
                        safe_text(rc.find('p', class_=lambda c: c and ('desc' in c.lower() or 'body' in c.lower()) if c else False)) or
                        safe_text(rc.find('div', class_=lambda c: c and 'desc' in c.lower() if c else False))
                    )
                    if reviewer or r_title or r_text:
                        review_data.append({
                            'Product_ID': product_id, 'Reviewer': reviewer,
                            'Review_Rating': r_rating, 'Review_Title': r_title,
                            'Review_Text': r_text,
                        })
                        added = True
                if not added:
                    review_data.append({
                        'Product_ID': product_id, 'Reviewer': '',
                        'Review_Rating': '', 'Review_Title': '', 'Review_Text': '',
                    })


        except Exception as e:
            print(f"    ⚠ Error: {e}")

driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

p_path = os.path.join(OUT_DIR, "nykaa_womens_shoes_products.csv")
r_path = os.path.join(OUT_DIR, "nykaa_womens_shoes_reviews.csv")

products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}  → {p_path}")
print(f"   Reviews  : {len(reviews_df)}  → {r_path}")
