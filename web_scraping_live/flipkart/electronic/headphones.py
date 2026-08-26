from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException
from bs4 import BeautifulSoup
import pandas as pd
import time

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
from config import get_output_dir
OUT_DIR = get_output_dir('flipkart', 'electronic')

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 10)

# ── TEST MODE ─────────────────────────────────────────────────────────────────
TEST_LIMIT = 5   # Comment out the `if count > TEST_LIMIT: break` to restore full scraping
# ─────────────────────────────────────────────────────────────────────────────

def dismiss_login_popup():
    """Dismiss Flipkart login popup if present."""
    try:
        close = driver.find_element(By.XPATH,
            "//button[contains(@class,'_2doB4z') or contains(@class,'_2KpZ6l')"
            " or @aria-label='Close' or text()='✕']")
        close.click()
        time.sleep(0.5)
    except Exception:
        pass


def scrape_reviews(product_id, product_link):
    """Fetch reviews from /product-reviews/ page (PDP has no individual review text)."""
    reviews_collected = []
    try:
        rev_url = product_link.replace("/p/", "/product-reviews/", 1).split("?")[0]
        driver.get(rev_url)
        time.sleep(3)
        dismiss_login_popup()
        time.sleep(1)
        r_soup = BeautifulSoup(driver.page_source, "lxml")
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
                    "Product_ID": product_id, "Reviewer": reviewer,
                    "Review_Rating": r_rating, "Review_Title": r_title,
                    "Review_Date": r_date, "Review_Text": r_text
                })
    except Exception as e:
        print(f"    ⚠ Reviews error: {e}")
    if not reviews_collected:
        reviews_collected.append({
            "Product_ID": product_id, "Reviewer": "", "Review_Rating": "",
            "Review_Title": "", "Review_Date": "", "Review_Text": ""
        })
    return reviews_collected



query = "headphones"

product_data = []
review_data = []
product_id_counter = 0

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

        print(f"\nOpening Product {count}")

        # ── TEST MODE LIMIT ──────────────────────────────────────────────────
        if count > TEST_LIMIT:
            print(f"  [TEST MODE] Stopping at {TEST_LIMIT} products.")
            break
        # ────────────────────────────────────────────────────────────────────

        try:
            driver.get(link)
            time.sleep(3)
            dismiss_login_popup()
            time.sleep(1)

            soup = BeautifulSoup(driver.page_source, "lxml")

            product_id_counter += 1
            product_id = product_id_counter

            def safe_text(tag):
                return tag.get_text(strip=True) if tag else ""

            # -------- Product Name --------
            name = safe_text(soup.find("span", class_="VU-ZEz"))
            if not name:
                name = safe_text(soup.find("span", class_="B_NuCI"))

            # -------- Price --------
            # Updated price detection — look for ₹ prefix
            price = ""
            for _tag in soup.find_all(attrs={"class": True}):
                _txt = _tag.get_text(strip=True)
                if _txt.startswith("₹") and len(_txt) < 15 and not price:
                    price = _txt
                    break
            if not price:
                price = safe_text(soup.find("div", class_="Nx9bqj CxhGGd"))
            if not price:
                price = safe_text(soup.find("div", class_="_30jeq3 _16Jk6d"))

            # -------- Rating --------
            rating = safe_text(soup.find("div", class_="XQDdHH"))

            # -------- Reviews Count --------
            no_of_reviews = safe_text(soup.find("span", class_="Wphh3N"))

            # -------- Brand --------
            brand = safe_text(soup.find("span", class_="mEh187"))

            # -------- Image --------
            img_tag = soup.find("img", class_="DByuf4")
            if not img_tag:
                img_tag = soup.find("img", class_="_396cs4")
            image = img_tag.get("src", "") if img_tag else ""

            # -------- Specs --------
            model_name = ""
            connectivity = ""
            colour = ""
            driver_type = ""
            form_factor = ""
            frequency_response = ""
            impedance = ""
            microphone = ""
            noise_cancellation = ""
            battery_life = ""
            warranty = ""

            spec_rows = soup.find_all("tr", class_="_1s_Smc")
            if not spec_rows:
                spec_rows = soup.find_all("tr")

            for row in spec_rows:
                cols = row.find_all("td")
                if len(cols) >= 2:
                    key = cols[0].get_text(strip=True)
                    value = cols[1].get_text(" ", strip=True)
                elif len(cols) == 1:
                    th = row.find("th")
                    if not th:
                        continue
                    key = safe_text(th)
                    value = cols[0].get_text(" ", strip=True)
                else:
                    continue

                if "Model" in key and "Name" in key:
                    model_name = value
                elif "Connectivity" in key or "Wireless" in key:
                    connectivity = value
                elif "Colour" in key or "Color" in key:
                    colour = value
                elif "Driver" in key:
                    driver_type = value
                elif "Form Factor" in key or "Headphone Type" in key:
                    form_factor = value
                elif "Frequency" in key:
                    frequency_response = value
                elif "Impedance" in key:
                    impedance = value
                elif "Microphone" in key:
                    microphone = value
                elif "Noise" in key:
                    noise_cancellation = value
                elif "Battery" in key and "Life" in key:
                    battery_life = value
                elif "Warranty" in key:
                    warranty = value

            product_data.append({
                "Product_ID": product_id,
                "Name": name,
                "Brand": brand,
                "Price": price,
                "Rating": rating,
                "No_of_Reviews": no_of_reviews,
                "Model_Name": model_name,
                "Connectivity": connectivity,
                "Colour": colour,
                "Driver_Type": driver_type,
                "Form_Factor": form_factor,
                "Frequency_Response": frequency_response,
                "Impedance": impedance,
                "Microphone": microphone,
                "Noise_Cancellation": noise_cancellation,
                "Battery_Life": battery_life,
                "Warranty": warranty,
                "Image": image,
                "Link": link
            })

            # -------- Reviews --------
            # ── Reviews from /product-reviews/ page ─────────────────────────
            for rev in scrape_reviews(product_id, link):
                review_data.append(rev)



        except Exception as e:
            print("Error:", e)

driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df = pd.DataFrame(review_data)

products_df.to_csv(os.path.join(OUT_DIR, "flipkart_headphones_products.csv"), index=False, encoding="utf-8-sig")
reviews_df.to_csv(os.path.join(OUT_DIR, "flipkart_headphones_reviews.csv"), index=False, encoding="utf-8-sig")

print("\nScraping Completed Successfully!")
print("Total Products:", len(products_df))
print("Total Reviews:", len(reviews_df))
print("\nProducts sample:")
print(products_df.head())
print("\nReviews sample:")
print(reviews_df.head())
