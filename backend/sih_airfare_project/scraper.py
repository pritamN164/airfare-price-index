import asyncio
import random
import re
from typing import Dict, List, Optional
import pandas as pd
from playwright.async_api import Page, async_playwright

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
]


def clean_price(price_str: str) -> Optional[int]:
    """Extracts pure numerical digits from raw string like 'Rs. 4,599'."""
    if not price_str:
        return None
    digits = re.sub(r"[^\d]", "", str(price_str))
    return int(digits) if digits else None


class FlightScraper:

    def __init__(self, target_ota: str = "easemytrip"):
        self.target_ota = target_ota
        self.extracted_records: List[Dict] = []

    async def scrape(
        self, origin: str, destination: str, travel_date: str
    ) -> List[Dict]:
        """Runs stealth scraper for target route."""
        # Target EaseMyTrip URL structure (Format: DD/MM/YYYY)
        target_url = f"https://www.easemytrip.com/flight-search/{origin}-{destination}-{travel_date}?ac=1&child=0&infant=0&class=E"

        print(
            f"[SCRAPER] Launching browser for: {origin} -> {destination}"
            f" ({travel_date})"
        )

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=False,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                ],
            )

            context = await browser.new_context(
                user_agent=random.choice(USER_AGENTS),
                viewport={"width": 1440, "height": 900},
                locale="en-IN",
                timezone_id="Asia/Kolkata",
            )

            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            """)

            page: Page = await context.new_page()

            try:
                print(f"[NAVIGATE] Opening {target_url}...")

                # FIX: Changed wait_until from "networkidle" to "domcontentloaded" to prevent timeouts
                await page.goto(
                    target_url, wait_until="domcontentloaded", timeout=60000
                )

                # Pause to let JavaScript dynamically fetch prices
                print(
                    "[WAIT] Page loaded. Pausing 8 seconds for flight price"
                    " cards..."
                )
                await page.wait_for_timeout(8000)

                # Scroll down to trigger lazy loading of fare rows
                await page.mouse.wheel(0, 800)
                await page.wait_for_timeout(3000)

                # Query potential DOM cards using multiple dynamic class selectors
                cards = await page.query_selector_all(
                    "div[class*='flt-list'], div[class*='row-top'],"
                    " div.row.top-mrg-1, div[id*='flt_'], div.ng-scope"
                )

                print(
                    f"[DOM] Scanned and located {len(cards)} raw card elements."
                )

                for card in cards:
                    text_content = await card.inner_text()
                    if not text_content or len(text_content) < 15:
                        continue

                    # Extract Airline Name
                    airline = "Unknown"
                    for a_name in [
                        "IndiGo",
                        "Air India",
                        "Akasa Air",
                        "SpiceJet",
                        "Vistara",
                        "Air India Express",
                    ]:
                        if a_name.lower() in text_content.lower():
                            airline = a_name
                            break

                    # Regex extraction for price digits
                    price_matches = re.findall(
                        r"(?:₹|Rs\.|INR)?\s*(\d{1,2},\d{3}|\d{4,5})",
                        text_content,
                    )

                    for raw_p in price_matches:
                        val = clean_price(raw_p)
                        if val and 2000 <= val <= 80000:
                            self.extracted_records.append(
                                {
                                    "portal": self.target_ota,
                                    "origin": origin,
                                    "destination": destination,
                                    "travel_date": travel_date,
                                    "airline": airline,
                                    "price_inr": val,
                                    "extraction_method": "dom_regex",
                                }
                            )

                if not self.extracted_records:
                    print(
                        "[DEBUG] No fares extracted. Saving page screenshot"
                        " 'debug_page.png'..."
                    )
                    await page.screenshot(path="debug_page.png", full_page=True)

            except Exception as e:
                print(f"[ERROR] Scrape execution error: {str(e)}")

            finally:
                await context.close()
                await browser.close()

        # Deduplicate records by airline & price
        unique_results = []
        seen = set()
        for item in self.extracted_records:
            identifier = f"{item['airline']}_{item['price_inr']}"
            if identifier not in seen:
                seen.add(identifier)
                unique_results.append(item)

        return unique_results


async def main():
    ORIGIN = "DEL"
    DESTINATION = "BOM"
    TRAVEL_DATE = "15/09/2026"  # DD/MM/YYYY

    scraper = FlightScraper(target_ota="easemytrip")
    results = await scraper.scrape(
        origin=ORIGIN, destination=DESTINATION, travel_date=TRAVEL_DATE
    )

    print(f"\n[DONE] Extracted {len(results)} flight fare quotes.")

    if results:
        df = pd.DataFrame(results)
        print("\n--- EXTRACTED FLIGHT FARES ---")
        print(df.head(15))
        df.to_csv("scraped_output.csv", index=False)
        print("\n[SUCCESS] Saved data to 'scraped_output.csv'!")


if __name__ == "__main__":
    asyncio.run(main())