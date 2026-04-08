import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import os


# =========================
# CONFIG
# =========================
URL = "https://www.imdb.com/chart/top/"
OUTPUT_DIR = "output"
WAIT_TIME = 10


# =========================
# DRIVER SETUP
# =========================
def setup_driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)
    return driver


# =========================
# SCRAPING FUNCTION
# =========================
def scrape_imdb_top_250(driver):
    wait = WebDriverWait(driver, WAIT_TIME)

    driver.get(URL)

    # Wait until movies load
    wait.until(EC.presence_of_all_elements_located(
        (By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item"))
    )

    movies = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")

    data = []

    for movie in movies:
        try:
            title = movie.find_element(By.CSS_SELECTOR, "h3").text

            metadata = movie.find_elements(By.CSS_SELECTOR, ".cli-title-metadata-item")

            year = metadata[0].text if len(metadata) > 0 else "N/A"
            runtime = metadata[1].text if len(metadata) > 1 else "N/A"
            age_rating = metadata[2].text if len(metadata) > 2 else "N/A"

            imdb_rating = movie.find_element(By.CSS_SELECTOR, ".ipc-rating-star--rating").text

            data.append({
                "Title": title,
                "Year": year,
                "Runtime": runtime,
                "Age Rating": age_rating,
                "IMDb Rating": imdb_rating
            })

        except Exception as e:
            print(f"⚠️ Skipping movie due to error: {e}")

    return data


# =========================
# DATA CLEANING
# =========================
def clean_data(df):
    df.drop_duplicates(inplace=True)
    df.fillna("N/A", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # Convert rating to float
    df["IMDb Rating"] = pd.to_numeric(df["IMDb Rating"], errors="coerce")

    return df


# =========================
# SAVE FUNCTION
# =========================
def save_to_excel(df):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(OUTPUT_DIR, f"imdb_top_250_{timestamp}.xlsx")

    df.to_excel(file_path, index=False)

    return file_path


# =========================
# MAIN PIPELINE
# =========================
def main():
    print("🚀 Starting IMDb Scraper...")

    driver = setup_driver()

    try:
        raw_data = scrape_imdb_top_250(driver)

        df = pd.DataFrame(raw_data)

        df = clean_data(df)

        file_path = save_to_excel(df)

        print(f"\n✅ Scraping completed successfully!")
        print(f"📁 File saved at: {file_path}")
        print(f"📊 Total records: {len(df)}")

    finally:
        driver.quit()


if __name__ == "__main__":
    main()