"""
Amazon India — Headphones / Earphones Scraper
Real-time data: Selenium + BeautifulSoup
Output: data/amazon/electronic/amazon_headphones_products.csv
        data/amazon/electronic/amazon_headphones_reviews.csv

Columns verified for Headphones:
  Model_Name, Form_Factor, Connectivity_Technology, Noise_Control,
  Battery_Life, Impedance, Frequency_Response, Water_Resistance,
  Warranty, Country_of_Origin (NO RAM, NO Screen Size, NO OS)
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

query   = "headphones"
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

            # ── Common fields ─────────────────────────────────────────────────
            name          = safe_text(soup.find("span", id="productTitle"))
            rating_tag    = soup.find("span", class_="a-icon-alt")
            rating        = safe_text(rating_tag)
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

            # ── Headphone-specific spec fields ──────────────────────────────
            model_name            = ""
            form_factor           = ""
            connectivity_tech     = ""
            noise_control         = ""
            battery_life          = ""
            impedance             = ""
            frequency_response    = ""
            water_resistance      = ""
            country               = ""
            color                 = ""

            for row in soup.find_all("tr"):
                th = row.find("th")
                td = row.find("td")
                if not th or not td:
                    continue
                key   = th.get_text(strip=True)
                value = td.get_text(" ", strip=True)
                kl    = key.lower()

                if "model name" in kl:
                    model_name = value
                elif any(k in kl for k in ["form factor", "headphone type", "ear placement"]):
                    form_factor = value
                elif any(k in kl for k in ["connectivity", "wireless", "bluetooth"]):
                    connectivity_tech = value
                elif any(k in kl for k in ["noise", "anc"]):
                    noise_control = value
                elif any(k in kl for k in ["battery", "playtime", "charging"]):
                    battery_life = value
                elif "impedance" in kl:
                    impedance = value
                elif "frequency" in kl:
                    frequency_response = value
                elif any(k in kl for k in ["water", "ipx", "sweat"]):
                    water_resistance = value
                elif "country" in kl:
                    country = value
                elif "color" in kl or "colour" in kl:
                    color = value

            product_data.append({
                "Product_ID":             product_id,
                "Name":                   name,
                "Brand":                  brand,
                "Rating":                 rating,
                "Price":                  price,
                "No_of_Reviews":          no_of_reviews,
                "Bought_Past_Month":      bought_past_month,
                "Warranty":               warranty,
                "Model_Name":             model_name,
                "Form_Factor":            form_factor,
                "Connectivity_Technology": connectivity_tech,
                "Noise_Control":          noise_control,
                "Battery_Life":           battery_life,
                "Impedance":              impedance,
                "Frequency_Response":     frequency_response,
                "Water_Resistance":       water_resistance,
                "Color":                  color,
                "Country_of_Origin":      country,
                "Image":                  image,
                "Link":                   link,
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

p_path = os.path.join(OUT_DIR, "amazon_headphones_products.csv")
r_path = os.path.join(OUT_DIR, "amazon_headphones_reviews.csv")

products_df.to_csv(p_path, index=False, encoding="utf-8-sig")
reviews_df.to_csv(r_path,  index=False, encoding="utf-8-sig")

print("\n✅ Scraping Completed!")
print(f"   Products : {len(products_df)}  → {p_path}")
print(f"   Reviews  : {len(reviews_df)}  → {r_path}")
print("\nProducts sample:")
print(products_df.head())