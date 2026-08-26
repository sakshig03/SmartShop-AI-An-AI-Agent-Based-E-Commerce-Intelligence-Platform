"""
Amazon India — Washing Machine Scraper
Output: data/amazon/home_appliances/amazon_washing_machine_products.csv
        data/amazon/home_appliances/amazon_washing_machine_reviews.csv
Columns: Capacity_KG, Energy_Rating, Wash_Programs, Loading_Type, Motor_Type, Spin_Speed_RPM, Country_of_Origin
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

query   = "washing+machine"
PAGES = 1
OUT_DIR = get_output_dir("amazon", "home_appliances")

product_data       = []
review_data        = []
product_id_counter = 0


def safe_text(tag):
    return tag.get_text(strip=True) if tag else ""


for page in range(1, PAGES + 1):

    print(f"\n── Search Page {page} ──────────────────")
    driver.get(f"https://www.amazon.in/s?k=washing+machine&page={page}")

    try:
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "a.a-link-normal.s-no-outline")
        ))
    except TimeoutException:
        print("  Timeout – skipping page")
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

            name          = safe_text(soup.find("span", id="productTitle"))
            rating        = safe_text(soup.find("span", class_="a-icon-alt"))
            price         = safe_text(soup.find("span", class_="a-price-whole"))
            brand         = safe_text(soup.find("span", class_="a-size-base po-break-word"))
            no_of_reviews = safe_text(soup.find("span", id="acrCustomerReviewText"))
            img           = soup.find("img", id="landingImage")
            image         = img.get("src", "") if img else ""

            warranty = ""
            try:
                w_el = driver.find_element(By.XPATH, "//a[contains(text(),'Warranty')]")
                warranty = w_el.text.strip()
            except NoSuchElementException:
                pass

            bought_past_month = ""
            bpm_els = driver.find_elements(By.ID, "social-proofing-faceout-title-tk_bought")
            if bpm_els:
                bought_past_month = bpm_els[0].text.strip()

            capacity_kg      = ""
            energy_rating    = ""
            wash_programs    = ""
            loading_type     = ""
            motor_type       = ""
            spin_speed       = ""
            model_name       = ""
            model_year       = ""
            country          = ""
            wash_temp        = ""
            auto_restart     = ""

            for row in soup.find_all("tr"):
                th = row.find("th")
                td = row.find("td")
                if not th or not td:
                    continue
                key   = th.get_text(strip=True)
                value = td.get_text(" ", strip=True)
                kl    = key.lower()
                if any(k in kl for k in ["capacity", "kg", "load"]):
                    capacity_kg = value
                elif any(k in kl for k in ["energy", "star rating", "bee"]):
                    energy_rating = value
                elif any(k in kl for k in ["program", "wash cycle", "wash count"]):
                    wash_programs = value
                elif any(k in kl for k in ["loading", "loader type", "top load", "front load"]):
                    loading_type = value
                elif "motor" in kl:
                    motor_type = value
                elif any(k in kl for k in ["spin speed", "rpm"]):
                    spin_speed = value
                elif "model name" in kl:
                    model_name = value
                elif "model year" in kl:
                    model_year = value
                elif "temperature" in kl or "wash temp" in kl:
                    wash_temp = value
                elif "restart" in kl or "auto restart" in kl:
                    auto_restart = value
                elif "country" in kl:
                    country = value

            product_data.append({
                "Product_ID":        product_id,
                "Name":              name,
                "Brand":             brand,
                "Rating":            rating,
                "Price":             price,
                "No_of_Reviews":     no_of_reviews,
                "Bought_Past_Month": bought_past_month,
                "Warranty":          warranty,
                "Capacity_KG":      capacity_kg,
                "Energy_Rating":    energy_rating,
                "Wash_Programs":    wash_programs,
                "Loading_Type":     loading_type,
                "Motor_Type":       motor_type,
                "Spin_Speed_RPM":   spin_speed,
                "Wash_Temperature": wash_temp,
                "Auto_Restart":     auto_restart,
                "Model_Name":       model_name,
                "Model_Year":       model_year,
                "Country_of_Origin": country,
                "Image":             image,
                "Link":              link,
            })

            reviews = soup.find_all("div", {"data-hook": "review"})
            if not reviews:
                review_data.append({
                    "Product_ID": product_id, "Reviewer": "",
                    "Review_Rating": "", "Review_Title": "",
                    "Review_Date": "", "Review_Text": "",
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
                    review_data.append({
                        "Product_ID":    product_id,
                        "Reviewer":      safe_text(reviewer),
                        "Review_Rating": safe_text(star),
                        "Review_Title":  safe_text(title),
                        "Review_Date":   safe_text(date),
                        "Review_Text":   body.get_text(" ", strip=True) if body else "",
                    })

        except Exception as e:
            print(f"    ⚠ Error: {e}")

driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df  = pd.DataFrame(review_data)

p_path = os.path.join(OUT_DIR, "amazon_washing_machine_products.csv")
r_path = os.path.join(OUT_DIR, "amazon_washing_machine_reviews.csv")

products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}  → {p_path}")
print(f"   Reviews  : {len(reviews_df)}  → {r_path}")
print("\nProducts sample:")
print(products_df.head())
