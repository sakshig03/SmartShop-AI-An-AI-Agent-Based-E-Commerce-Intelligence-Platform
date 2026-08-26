from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
import time

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config import get_output_dir
OUT_DIR = get_output_dir('myntra')

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 15)

# ── TEST MODE ─────────────────────────────────────────────────────────────────
TEST_LIMIT = 5   # Comment out the `if count > TEST_LIMIT: break` to restore full scraping
# ─────────────────────────────────────────────────────────────────────────────

def dismiss_myntra_popup():
    """Dismiss Myntra login popup if present."""
    try:
        close = driver.find_element(By.XPATH,
            "//span[contains(@class,'myntraweb-sprite') and contains(@class,'loginBar')]"
            "|//button[contains(@class,'loginBar-close')]"
            "|//div[@class='login-close-button']"
            "|//button[contains(@class,'close') and @aria-label]")
        close.click()
        import time as _t
        _t.sleep(0.5)
    except Exception:
        pass



# Myntra uses category-based URLs for search
search_url = "https://www.myntra.com/jeans?rawQuery=mens+jeans"

product_data = []
review_data = []
product_id_counter = 0

# Number of pages to scrape (Myntra uses infinite scroll but has page param)
for page in range(1, 2):

    print(f"\nOpening Search Page {page}")

    driver.get(f"https://www.myntra.com/mens-jeans?p={page}")
    time.sleep(4)

    # Scroll down to load all products
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "lxml")

    # Myntra product links are in anchor tags with class product-base
    product_links = []
    product_cards = soup.find_all("li", class_="product-base")

    for card in product_cards:
        a_tag = card.find("a")
        if a_tag:
            href = a_tag.get("href", "")
            if href:
                full_link = "https://www.myntra.com/" + href.lstrip("/")
                product_links.append(full_link)

    product_links = list(dict.fromkeys(product_links))
    print(f"Products Found: {len(product_links)}")

    for count, link in enumerate(product_links, start=1):

        print(f"\nOpening Product {count}")

        # TEST MODE
        if count > TEST_LIMIT:
            print(f"  [TEST MODE] Stopping at {TEST_LIMIT} products.")
            break

        try:
            driver.get(link)
            time.sleep(4)

            # Scroll to load all product details
            driver.execute_script("window.scrollTo(0, 600);")
            time.sleep(2)

            soup = BeautifulSoup(driver.page_source, "lxml")

            product_id_counter += 1
            product_id = product_id_counter

            def safe_text(tag):
                return tag.get_text(strip=True) if tag else ""

            # -------- Product Name --------
            name_tag = soup.find("h1", class_="pdp-title")
            name = safe_text(name_tag)

            # -------- Brand --------
            brand_tag = soup.find("h1", class_="pdp-name")
            brand = safe_text(brand_tag)

            # -------- Price --------
            price_tag = soup.find("span", class_="pdp-price")
            if not price_tag:
                price_tag = soup.find("strong")
            price = safe_text(price_tag)

            # -------- Discounted Price --------
            discount_tag = soup.find("span", class_="pdp-discount")
            discount = safe_text(discount_tag)

            # -------- Rating --------
            rating_tag = soup.find("div", class_="index-overallRating")
            rating = safe_text(rating_tag)

            # -------- No of Reviews --------
            review_count_tag = soup.find("div", class_="index-ratingsCount")
            no_of_reviews = safe_text(review_count_tag)

            # -------- Image --------
            img_tag = soup.find("img", class_="image-grid-imageContainer")
            if not img_tag:
                img_tag = soup.find("div", class_="image-grid-col50")
                if img_tag:
                    img_tag = img_tag.find("img")
            image = img_tag.get("src", "") if img_tag else ""

            # -------- Product Specs --------
            colour = ""
            fabric = ""
            fit = ""
            pattern = ""
            rise_style = ""
            leg_style = ""
            occasion = ""
            country = ""
            care = ""

            # Myntra specs are in a details section with key-value rows
            detail_rows = soup.find_all("div", class_="pdp-nameContainer")
            for row in detail_rows:
                spans = row.find_all("span")
                if len(spans) >= 2:
                    key = spans[0].get_text(strip=True)
                    value = spans[1].get_text(strip=True)

                    if "Colour" in key or "Color" in key:
                        colour = value
                    elif "Fabric" in key or "Material" in key:
                        fabric = value
                    elif "Fit" in key:
                        fit = value
                    elif "Pattern" in key:
                        pattern = value
                    elif "Rise" in key:
                        rise_style = value
                    elif "Leg" in key:
                        leg_style = value
                    elif "Occasion" in key:
                        occasion = value
                    elif "Country" in key:
                        country = value
                    elif "Care" in key:
                        care = value

            # Also check table rows
            rows = soup.find_all("tr")
            for row in rows:
                th = row.find("th")
                td = row.find("td")
                if not th or not td:
                    continue
                key = safe_text(th)
                value = safe_text(td)
                if "Colour" in key or "Color" in key:
                    colour = value
                elif "Fabric" in key or "Material" in key:
                    fabric = value
                elif "Fit" in key:
                    fit = value
                elif "Pattern" in key:
                    pattern = value
                elif "Rise" in key:
                    rise_style = value
                elif "Leg" in key:
                    leg_style = value
                elif "Occasion" in key:
                    occasion = value
                elif "Country" in key:
                    country = value
                elif "Care" in key:
                    care = value

            product_data.append({
                "Product_ID": product_id,
                "Name": name,
                "Brand": brand,
                "Price": price,
                "Discount": discount,
                "Rating": rating,
                "No_of_Reviews": no_of_reviews,
                "Colour": colour,
                "Fabric": fabric,
                "Fit": fit,
                "Pattern": pattern,
                "Rise_Style": rise_style,
                "Leg_Style": leg_style,
                "Occasion": occasion,
                "Country_of_Origin": country,
                "Care_Instructions": care,
                "Image": image,
                "Link": link
            })

            # -------- Reviews --------
            # Myntra shows reviews in a separate section
            # ── Reviews ─────────────────────────────────────────────────
            # Scroll down to trigger review lazy-load
            driver.execute_script("window.scrollTo(0, 2500);")
            time.sleep(2)
            soup = BeautifulSoup(driver.page_source, "lxml")

            review_containers = []
            # Try multiple Myntra review container selectors (they change frequently)
            for sel in [
                {"class": "user-review-reviewWrapper"},
                {"class": "detailed-reviews-userReview"},
                {"class": lambda c: c and "userReview" in c},
                {"class": lambda c: c and "reviewWrapper" in c},
                {"attrs": {"data-testid": "review-card"}},
            ]:
                try:
                    if "class" in sel and callable(sel["class"]):
                        review_containers = soup.find_all("div", class_=sel["class"])
                    elif "attrs" in sel:
                        review_containers = soup.find_all(attrs=sel["attrs"])
                    else:
                        review_containers = soup.find_all("div", class_=sel["class"])
                    if review_containers:
                        break
                except Exception:
                    pass

            if not review_containers:
                review_data.append({
                    "Product_ID": product_id, "Reviewer": "",
                    "Review_Rating": "", "Review_Title": "", "Review_Text": ""
                })
            else:
                for review in review_containers:
                    reviewer = (
                        safe_text(review.find("div", class_=lambda c: c and "authorInfo" in c)) or
                        safe_text(review.find("span", class_="user-review-author")) or
                        safe_text(review.find("div", class_=lambda c: c and "author" in c.lower() if c else False))
                    )
                    r_rating = (
                        safe_text(review.find("div", class_=lambda c: c and "rating" in c.lower() if c else False)) or
                        safe_text(review.find("span", class_=lambda c: c and "rating" in c.lower() if c else False))
                    )
                    r_title = (
                        safe_text(review.find("p", class_="user-review-title")) or
                        safe_text(review.find("p", class_=lambda c: c and "title" in c.lower() if c else False)) or
                        safe_text(review.find("h4"))
                    )
                    r_text = (
                        safe_text(review.find("div", class_=lambda c: c and "description" in c.lower() if c else False)) or
                        safe_text(review.find("p", class_=lambda c: c and "description" in c.lower() if c else False)) or
                        safe_text(review.find("p", class_=lambda c: c and "body" in c.lower() if c else False)) or
                        safe_text(review.find("div", class_=lambda c: c and "text" in c.lower() if c else False))
                    )
                    review_data.append({
                        "Product_ID": product_id, "Reviewer": reviewer,
                        "Review_Rating": r_rating, "Review_Title": r_title,
                        "Review_Text": r_text
                    })



        except Exception as e:
            print("Error:", e)

driver.quit()

products_df = pd.DataFrame(product_data)
reviews_df = pd.DataFrame(review_data)

products_df.to_csv(os.path.join(OUT_DIR, "myntra_mens_jeans_products.csv"), index=False, encoding="utf-8-sig")
reviews_df.to_csv(os.path.join(OUT_DIR, "myntra_mens_jeans_reviews.csv"), index=False, encoding="utf-8-sig")

print("\nScraping Completed Successfully!")
print("Total Products:", len(products_df))
print("Total Reviews:", len(reviews_df))
print("\nProducts sample:")
print(products_df.head())
print("\nReviews sample:")
print(reviews_df.head())
