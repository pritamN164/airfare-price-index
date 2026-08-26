import os
import re
import time
from typing import Dict, List, Optional
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def clean_price(price_val) -> Optional[int]:
    """Cleans raw string or numeric inputs into pure integers."""
    if not price_val:
        return None
    digits = re.sub(r"[^\d]", "", str(price_val))
    return int(digits) if digits else None


class FlightScraper:

    def __init__(self):
        self.scraped_records: List[Dict] = []

    def get_driver(self) -> webdriver.Chrome:
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--incognito")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option(
            "excludeSwitches", ["enable-automation"]
        )
        options.add_experimental_option("useAutomationExtension", False)

        # Direct pointer to system Google Chrome installation on macOS
        options.binary_location = (
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        )

        driver = webdriver.Chrome(options=options)
        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () =>"
            " undefined})"
        )
        return driver

    def scrape_makemytrip(
        self, origin: str, destination: str, travel_date: str
    ) -> List[Dict]:
        target_url = (
            f"https://www.makemytrip.com/flight/search?"
            f"itinerary={origin}-{destination}-{travel_date}&"
            f"tripType=O&paxType=A-1_C-0_I-0&intl=false&cabinClass=E"
        )

        print(
            f"\n[SCANNING] Portal: MAKEMYTRIP | Route: {origin}->{destination}"
            f" ({travel_date})"
        )

        driver = self.get_driver()

        try:
            print("[INIT] Loading homepage to acquire session tokens...")
            driver.get("https://www.makemytrip.com")
            time.sleep(3)

            try:
                driver.find_element(By.TAG_NAME, "body").click()
                time.sleep(1)
            except Exception:
                pass

            print(f"[NAVIGATE] Opening search URL: {target_url}")
            driver.get(target_url)

            wait = WebDriverWait(driver, 20)
            try:
                wait.until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//div[contains(@class, 'price')]")
                    )
                )
                print("[SUCCESS] Flight listings loaded successfully!")
            except Exception:
                print(
                    "[WARN] Dynamic timeout reached. Attempting page content"
                    " extraction..."
                )

            for i in range(1, 5):
                driver.execute_script(f"window.scrollTo(0, {i * 400});")
                time.sleep(1.2)

            page_source = driver.page_source
            raw_prices = re.findall(
                r"(?:₹|Rs\.|INR)?\s*(\d{1,2},\d{3}|\d{4,5})", page_source
            )

            route_records = []
            for raw_p in raw_prices:
                price = clean_price(raw_p)
                if price and 2500 <= price <= 85000:
                    record = {
                        "portal": "makemytrip",
                        "origin": origin,
                        "destination": destination,
                        "travel_date": travel_date,
                        "airline": "DOM Extracted",
                        "price_inr": price,
                        "source": "selenium_stealth",
                    }
                    route_records.append(record)
                    self.scraped_records.append(record)

        except Exception as e:
            print(f"[ERROR] Execution failed for {origin}->{destination}: {str(e)}")
        finally:
            driver.quit()

        unique_route_results = []
        seen = set()
        for rec in route_records:
            key = f"{rec['origin']}_{rec['destination']}_{rec['price_inr']}"
            if key not in seen:
                seen.add(key)
                unique_route_results.append(rec)

        return unique_route_results


def main():
    scraper = FlightScraper()

    routes = [
        {"origin": "DEL", "destination": "BOM", "date": "15/09/2026"},
        {"origin": "BLR", "destination": "DEL", "date": "15/09/2026"},
        {"origin": "CCU", "destination": "MAA", "date": "15/09/2026"},
    ]

    all_results = []

    for route in routes:
        results = scraper.scrape_makemytrip(
            route["origin"], route["destination"], route["date"]
        )
        all_results.extend(results)
        time.sleep(3)

    print("\n==========================================")
    print(f"[COMPLETED] Total Fares Extracted Across Routes: {len(all_results)}")
    print("==========================================")

    if all_results:
        df = pd.DataFrame(all_results)
        print("\n", df.head(20))
        df.to_csv("mmt_uc_output.csv", index=False)
        print("\n[SUCCESS] Saved all route data to 'mmt_uc_output.csv'!")


if __name__ == "__main__":
    main()