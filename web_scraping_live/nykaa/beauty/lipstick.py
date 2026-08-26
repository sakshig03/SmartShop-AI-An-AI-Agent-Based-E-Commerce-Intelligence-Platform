"""
Nykaa — Lipstick Scraper (Beauty)
Real-time data: Selenium + BeautifulSoup
Correct URL: /makeup/lips/lipstick/c/253  (Lipstick = category 253)
Output: data/nykaa/beauty/nykaa_lipstick_products.csv
        data/nykaa/beauty/nykaa_lipstick_reviews.csv

Columns verified for Lipstick category:
  Shade, Finish, Formula/Product_Type, Key_Ingredients,
  Volume_Weight, Skin_Type_Suitability, Country_of_Origin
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

# ── Verified Nykaa Lipstick category URL ──────────────────────────────────────
# Category 253 = Lips > Lipstick on nykaa.com (NOT 16 which is Nails)
BASE_URL = "https://www.nykaa.com/makeup/lips/lipstick/c/253"
PAGES = 1
TEST_LIMIT = 5   # Comment out the `if count > TEST_LIMIT: break` to restore full scraping
OUT_DIR  = get_output_dir("nykaa", "beauty")

product_data       = []
review_data        = []
product_id_counter = 0


def safe_text(tag):
    return tag.get_text(strip=True) if tag else ""


for page in range(1, PAGES + 1):

    print(f"\n── Search Page {page} ──────────────────")

    url = f"{BASE_URL}?page_no={page}&ptype=lst"
    driver.get(url)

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
        if "/p/" in href and "nykaa.com" not in href:
            full = "https://www.nykaa.com" + href
            product_links.append(full)
        elif "/p/" in href and "nykaa.com" in href:
            product_links.append(href)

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
            name  = safe_text(soup.find("h1"))
            brand = safe_text(soup.find("p",   class_=lambda c: c and "brand" in c.lower())) or \
                    safe_text(soup.find("a",   class_=lambda c: c and "brand" in c.lower()))
            price = safe_text(soup.find("span", class_=lambda c: c and "price" in c.lower()))
            mrp   = safe_text(soup.find("span", class_=lambda c: c and "mrp"   in c.lower() or
                                                                       (c and "strike" in c.lower())))
            discount = safe_text(soup.find("span", class_=lambda c: c and ("discount" in c.lower() or
                                                                             "off" in c.lower())))

            # Rating
            rating_tag = soup.find("span", class_=lambda c: c and "rating" in c.lower())
            rating = safe_text(rating_tag)

            # Review count
            review_count_tag = soup.find("span", class_=lambda c: c and "review" in c.lower() and
                                                                         "count" in c.lower())
            no_of_reviews = safe_text(review_count_tag)

            # Image
            img_tag = soup.find("img", class_=lambda c: c and "product" in c.lower())
            if not img_tag:
                img_tag = soup.find("img", src=lambda s: s and "nykaa" in s)
            image = img_tag.get("src", "") if img_tag else ""

            # ── Lipstick-specific spec fields ─────────────────────────────────
            shade          = ""
            finish         = ""
            formula        = ""   # product form: liquid, bullet, matte, etc.
            key_ingredients= ""
            volume_weight  = ""
            skin_suitability = ""
            country        = ""

            # Nykaa spec items: look for <li> items with key: value pattern
            spec_items = soup.find_all("li")
            for item in spec_items:
                text = item.get_text(" ", strip=True)
                if ":" in text:
                    parts = text.split(":", 1)
                    key   = parts[0].strip()
                    value = parts[1].strip()

                    kl = key.lower()
                    if any(k in kl for k in ["shade", "colour", "color"]):
                        shade = value
                    elif "finish" in kl:
                        finish = value
                    elif any(k in kl for k in ["formula", "product type", "form", "type"]):
                        formula = value
                    elif any(k in kl for k in ["ingredient", "key"]):
                        key_ingredients = value
                    elif any(k in kl for k in ["volume", "weight", "quantity", "net content", "size"]):
                        volume_weight = value
                    elif any(k in kl for k in ["skin type", "suitable"]):
                        skin_suitability = value
                    elif "country" in kl:
                        country = value

            # Also check description div / table rows
            for row in soup.find_all("tr"):
                th = row.find("th") or row.find("td")
                td_all = row.find_all("td")
                if len(td_all) >= 2:
                    key   = td_all[0].get_text(strip=True)
                    value = td_all[1].get_text(strip=True)
                elif th:
                    key = th.get_text(strip=True)
                    td  = row.find("td")
                    value = td.get_text(strip=True) if td else ""
                else:
                    continue

                kl = key.lower()
                if any(k in kl for k in ["shade", "colour", "color"]) and not shade:
                    shade = value
                elif "finish" in kl and not finish:
                    finish = value
                elif any(k in kl for k in ["formula", "product type", "form"]) and not formula:
                    formula = value
                elif any(k in kl for k in ["ingredient"]) and not key_ingredients:
                    key_ingredients = value
                elif any(k in kl for k in ["volume", "weight", "quantity", "net content"]) and not volume_weight:
                    volume_weight = value
                elif any(k in kl for k in ["skin type", "suitable"]) and not skin_suitability:
                    skin_suitability = value
                elif "country" in kl and not country:
                    country = value

            # ── Append product ────────────────────────────────────────────────
            product_data.append({
                "Product_ID":          product_id,
                "Name":                name,
                "Brand":               brand,
                "Price":               price,
                "MRP":                 mrp,
                "Discount":            discount,
                "Rating":              rating,
                "No_of_Reviews":       no_of_reviews,
                "Shade":               shade,
                "Finish":              finish,
                "Formula":             formula,
                "Key_Ingredients":     key_ingredients,
                "Volume_Weight":       volume_weight,
                "Skin_Suitability":    skin_suitability,
                "Country_of_Origin":   country,
                "Image":               image,
                "Link":                link,
            })


            # ── Reviews ─────────────────────────────────────────────────────
            # Scroll deep to trigger lazy-loaded review section
            driver.execute_script("window.scrollTo(0, 3000);")
            time.sleep(2)
            soup = BeautifulSoup(driver.page_source, "lxml")

            review_containers = []
            # Nykaa uses dynamically generated class names - try data-testid + text heuristics
            for rev_class in [
                lambda c: c and "ReviewCard" in c,
                lambda c: c and "review-card" in c.lower(),
                lambda c: c and "UserReview" in c,
                lambda c: c and "user-review" in c.lower(),
                lambda c: c and "ProductReview" in c,
                lambda c: c and "customerReview" in c.lower(),
            ]:
                review_containers = soup.find_all("div", class_=rev_class)
                if review_containers:
                    break
            
            if not review_containers:
                # Fallback: find any div with author + text children hinting at review
                candidates = []
                for d in soup.find_all("div"):
                    text = d.get_text(strip=True)
                    child_count = len(d.find_all(["p", "span"]))
                    if child_count >= 2 and 30 < len(text) < 600:
                        cls_str = " ".join(d.get("class", []))
                        if any(x in cls_str.lower() for x in ["review", "rating", "customer", "user"]):
                            candidates.append(d)
                review_containers = candidates[:10]

            if not review_containers:
                review_data.append({
                    "Product_ID":    product_id,
                    "Reviewer":      "",
                    "Review_Rating": "",
                    "Review_Title":  "",
                    "Review_Text":   "",
                })
            else:
                added = False
                for rc in review_containers:
                    reviewer = (
                        safe_text(rc.find("span", class_=lambda c: c and ("author" in c.lower() or "name" in c.lower()) if c else False)) or
                        safe_text(rc.find("p",    class_=lambda c: c and "author" in c.lower() if c else False)) or
                        safe_text(rc.find("div",  class_=lambda c: c and "author" in c.lower() if c else False))
                    )
                    r_rating = (
                        safe_text(rc.find("span", class_=lambda c: c and "rating" in c.lower() if c else False)) or
                        safe_text(rc.find("div",  class_=lambda c: c and "rating" in c.lower() if c else False))
                    )
                    r_title  = (
                        safe_text(rc.find("p",   class_=lambda c: c and "title"  in c.lower() if c else False)) or
                        safe_text(rc.find("div", class_=lambda c: c and "title"  in c.lower() if c else False)) or
                        safe_text(rc.find("h4")) or
                        safe_text(rc.find("h3"))
                    )
                    r_text   = (
                        safe_text(rc.find("p",   class_=lambda c: c and ("desc" in c.lower() or "body" in c.lower() or "text" in c.lower()) if c else False)) or
                        safe_text(rc.find("div", class_=lambda c: c and ("desc" in c.lower() or "body" in c.lower()) if c else False))
                    )
                    if reviewer or r_title or r_text:
                        review_data.append({
                            "Product_ID":    product_id,
                            "Reviewer":      reviewer,
                            "Review_Rating": r_rating,
                            "Review_Title":  r_title,
                            "Review_Text":   r_text,
                        })
                        added = True
                if not added:
                    review_data.append({
                        "Product_ID":    product_id,
                        "Reviewer":      "",
                        "Review_Rating": "",
                        "Review_Title":  "",
                        "Review_Text":   "",
                    })


        except Exception as e:
            print(f"    ⚠ Error: {e}")

driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

p_path = os.path.join(OUT_DIR, "nykaa_lipstick_products.csv")
r_path = os.path.join(OUT_DIR, "nykaa_lipstick_reviews.csv")

products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}  → {p_path}")
print(f"   Reviews  : {len(reviews_df)}  → {r_path}")
print("\nProducts sample:")
print(products_df.head())
