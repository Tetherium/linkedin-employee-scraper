import os
import sys
import time
import re
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service as ChromeService

# Config
HEADLESS = False  
PAGE_LOAD_TIMEOUT = 15
ELEMENT_WAIT = 10  
POLITE_PAUSE = 1.0 

SELECTORS = [
    ("css", "a.org-top-card-summary-info-list__info-item-link span"),
    ("css", "span.org-top-card-summary-info-list__info-item"),
    ("xpath", "//a[contains(@href,'/search/results/people')]/span"),
    ("xpath", "//div[contains(@class,'org-top-card-summary-info-list')]//a//span"),
    ("xpath", "//span[contains(translate(., 'ÇALIŞAN', 'çalışan'), 'çalışan')]"),
    ("xpath", "//span[contains(translate(., 'EMPLOYEE', 'employee'), 'employee')]"),
]

def normalize_count(text):
    if not text or not isinstance(text, str):
        return None, None
    raw = text.strip()
    match = re.search(r"([\d\.,\s]+[KkMm]?)", raw)
    if not match:
        return raw, None
    
    val_str = match.group(1).replace(" ", "").replace(",", "")
    if "." in val_str and len(val_str.split(".")[-1]) == 3:
        val_str = val_str.replace(".", "")

    try:
        multiplier = 1
        low_val = val_str.lower()
        if 'k' in low_val:
            multiplier = 1000
            val_str = low_val.replace('k', '')
        elif 'm' in low_val:
            multiplier = 1000000
            val_str = low_val.replace('m', '')
        
        numeric_val = int(float(val_str) * multiplier)
        return f"{numeric_val:,}+", numeric_val
    except:
        return raw, None

def get_employee_text(driver):
    for how, sel in SELECTORS:
        try:
            target = (By.CSS_SELECTOR, sel) if how == "css" else (By.XPATH, sel)
            el = WebDriverWait(driver, ELEMENT_WAIT).until(EC.presence_of_element_located(target))
            txt = el.text.strip()
            if txt and any(w in txt.lower() for w in ['çalışan', 'employee', 'people', 'kişi']):
                return txt
        except:
            continue
    return None

def main(input_file, output_file):
    try:
        df = pd.read_excel(input_file)
        # Auto-detect LinkedIn URL column
        url_col = next((c for c in df.columns if "linkedin" in str(c).lower()), df.columns[0])
        if "linkedin.com" in str(df.columns[0]).lower():
            df = pd.read_excel(input_file, header=None)
            df.columns = [f"col_{i}" for i in range(len(df.columns))]
            url_col = df.columns[0]
    except Exception as e:
        print(f"File Error: {e}")
        return

    options = webdriver.ChromeOptions()
    if HEADLESS: options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])

    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)

    driver.get("https://www.linkedin.com/login")
    print("Please log in and press Enter in this terminal...")
    input("Press Enter after you see the LinkedIn feed...")

    df["employees_raw"] = ""
    df["employees_normalized"] = ""
    df["status"] = ""

    for idx, row in df.iterrows():
        url = str(row[url_col]).strip()
        if "linkedin.com/company" not in url:
            df.at[idx, "status"] = "invalid_url"
            continue

        print(f"[{idx+1}/{len(df)}] Processing: {url}")
        try:
            driver.get(url)
            time.sleep(POLITE_PAUSE)
            raw = get_employee_text(driver)
            if raw:
                norm, _ = normalize_count(raw)
                df.at[idx, "employees_raw"], df.at[idx, "employees_normalized"] = raw, norm
                df.at[idx, "status"] = "success"
            else:
                df.at[idx, "status"] = "not_found"
        except Exception as e:
            df.at[idx, "status"] = "error"

    df.to_excel(output_file, index=False)
    print(f"Done! Results saved to {output_file}")
    driver.quit()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python script.py <input.xlsx> <output.xlsx>")
    else:
        main(sys.argv[1], sys.argv[2])