"""
Amazon India — Mobile / Smartphone Scraper
Real-time data: Selenium (Chrome) + BeautifulSoup
Output: data/amazon/electronic/amazon_mobile_products.csv
        data/amazon/electronic/amazon_mobile_reviews.csv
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

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(options=options)
wait   = WebDriverWait(driver, 15)

query   = "smartphone"
PAGES = 1
OUT_DIR = get_output_dir("amazon", "electronic")

product_data       = []
review_data        = []
product_id_counter = 0


def safe_text(tag):
    return tag.get_text(strip=True) if tag else ""


for page in range(1, PAGES + 1):

    print(f"\n── Search Page {page} ──────────────────")

    driver.get(f"https://www.amazon.in/s?k={query}&page={page}")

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

    for count, link in enumerate(links, start=1):

        print(f"\n  [{count}/{len(links)}] Opening product...")

        try:
            driver.get(link)

            try:
                wait.until(EC.presence_of_element_located((By.ID, "productTitle")))
            except TimeoutException:
                pass

            time.sleep(1)

            soup = BeautifulSoup(driver.page_source, "lxml")

            product_id_counter += 1
            product_id = product_id_counter

            # ── Common fields ─────────────────────────────────────────────────
            name = safe_text(soup.find("span", id="productTitle"))

            rating_tag = soup.find("span", class_="a-icon-alt")
            rating = safe_text(rating_tag)

            price = safe_text(soup.find("span", class_="a-price-whole"))

            brand = safe_text(soup.find("span", class_="a-size-base po-break-word"))

            no_of_reviews = safe_text(soup.find("span", id="acrCustomerReviewText"))

            bought_past_month = ""
            bpm_els = driver.find_elements(By.ID, "social-proofing-faceout-title-tk_bought")
            if bpm_els:
                bought_past_month = bpm_els[0].text.strip()

            # EMI — look for the EMI feature div
            emi = ""
            emi_div = soup.find("div", id="imemi_feature_div")
            if emi_div:
                emi = emi_div.get_text(" ", strip=True)[:120]

            warranty = ""
            try:
                w_el = driver.find_element(By.XPATH, "//a[contains(text(),'Warranty')]")
                warranty = w_el.text.strip()
            except NoSuchElementException:
                pass

            # Image — try both class variants
            img = soup.find("img", id="landingImage") or \
                  soup.find("img", class_="a-dynamic-image a-stretch-horizontal media-block-image-tag")
            image = img.get("src", "") if img else ""

            # ── Spec table ────────────────────────────────────────────────────
            operating_system          = ""
            screen_size               = ""
            country                   = ""
            model_year                = ""
            ram                       = ""
            storage                   = ""
            front_camera_resolution   = ""
            back_camera_resolution    = ""
            video_camera_resolution   = ""
            display_type              = ""
            cellular_technology       = ""
            battery_capacity          = ""
            sim_card_slot             = ""
            battery_life_per_day      = ""

            for row in soup.find_all("tr"):
                th = row.find("th")
                td = row.find("td")
                if not th or not td:
                    continue
                key   = th.get_text(strip=True)
                value = td.get_text(" ", strip=True)

                if key == "Operating System":
                    operating_system = value
                elif key in ("Screen Size", "Screen Size Unit of Measure"):
                    screen_size = value
                elif key == "Country of Origin":
                    country = value
                elif key == "Model Year":
                    model_year = value
                elif key in ("RAM Memory Installed", "RAM"):
                    ram = value
                elif key == "Memory Storage Capacity":
                    storage = value
                elif key == "Front Photo Sensor Resolution":
                    front_camera_resolution = value
                elif key == "Rear Facing Camera Photo Sensor Resolution":
                    back_camera_resolution = value
                elif key == "Effective Video Resolution":
                    video_camera_resolution = value
                elif key == "Display Type":
                    display_type = value
                elif key == "Cellular Technology":
                    cellular_technology = value
                elif key == "Battery Capacity":
                    battery_capacity = value
                elif key == "SIM Card Slot Count":
                    sim_card_slot = value
                elif key == "Phone Talk Time":
                    battery_life_per_day = value

            product_data.append({
                "Product_ID":              product_id,
                "Name":                    name,
                "Brand":                   brand,
                "Rating":                  rating,
                "Price":                   price,
                "No_of_Reviews":           no_of_reviews,
                "Bought_Past_Month":       bought_past_month,
                "EMI":                     emi,
                "Warranty":                warranty,
                "Operating_System":        operating_system,
                "Screen_Size":             screen_size,
                "Country_of_Origin":       country,
                "Model_Year":              model_year,
                "RAM":                     ram,
                "Storage":                 storage,
                "Front_Camera":            front_camera_resolution,
                "Back_Camera":             back_camera_resolution,
                "Video_Camera":            video_camera_resolution,
                "Display_Type":            display_type,
                "Cellular_Technology":     cellular_technology,
                "Battery_Capacity":        battery_capacity,
                "SIM_Card_Slot":           sim_card_slot,
                "Battery_Life_Per_Day":    battery_life_per_day,
                "Image":                   image,
                "Link":                    link,
            })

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

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

p_path = os.path.join(OUT_DIR, "amazon_mobile_products.csv")
r_path = os.path.join(OUT_DIR, "amazon_mobile_reviews.csv")

products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}  → {p_path}")
print(f"   Reviews  : {len(reviews_df)}  → {r_path}")
print("\nProducts sample:")
print(products_df.head())
print("\nReviews sample:")
print(reviews_df.head())