import json, sys
from datetime import datetime, timedelta, UTC
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright

SELECTORS = {
    "ORIGIN_INPUT": "(//input[@id='anguScroll_value'])[1]",  # First input (Origin)
    "DESTINATION_INPUT": "(//input[@id='anguScroll_value'])[2]",
    "DATE_LABEL": "label.datepicker.search-date",
    "SEARCH_BUTTON": "button[ng-click*='SearchFlight'], input[value='Search'], .btn-search",
    "CALENDAR_DATE_CELL": "span.spn_low_cell",
    "LOADING_INDICATOR": "#ajax-loader-search",
    "FLIGHT_RESULT_CARD": "#tabOnward div.row.mt-0 > div > div"
}

def get_future_date_str(days=7) -> str:
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")

def scrape_flights(origin: str, destination: str, journey_date: str) -> List[Dict[str, Any]]:
    flight_data = []
    search_datetime_utc = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    if origin.strip().lower() == destination.strip().lower():
        print(f"Invalid search: Origin and destination are the same ({origin}).")
        return flight_data

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        try:
            print(f"Navigating to BudgetTicket... (Origin={origin}, Dest={destination})")
            page.goto("https://www.budgetticket.in", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1000)

            origin_input = page.locator(SELECTORS["ORIGIN_INPUT"])
            destination_input = page.locator(SELECTORS["DESTINATION_INPUT"])

            # Type origin
            origin_input.click(force=True)
            page.wait_for_timeout(300)
            for ch in origin:
                origin_input.press(ch)
                page.wait_for_timeout(80)

            page.wait_for_timeout(1000)
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")

            # Type destination
            destination_input.click(force=True)
            page.wait_for_timeout(300)
            for ch in destination:
                destination_input.press(ch)
                page.wait_for_timeout(80)

            page.wait_for_timeout(1000)
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")
            page.wait_for_timeout(1000)

            # Select date
            print(f"Selecting journey date: {journey_date}")
            page.click(SELECTORS["DATE_LABEL"])
            target_day = str(datetime.strptime(journey_date, "%Y-%m-%d").day)
            date_selector = f"{SELECTORS['CALENDAR_DATE_CELL']}:has-text('{target_day}')"
            page.click(date_selector, timeout=10000)
            page.wait_for_timeout(1000)

            # Click search
            print("Searching flights...")
            page.locator(SELECTORS["SEARCH_BUTTON"]).first.click()

            # Wait for results loader
            print("Waiting for results to load...")
            try:
                page.wait_for_selector(SELECTORS["LOADING_INDICATOR"], state="hidden", timeout=60000)
            except:
                print("Loader not found or already hidden.")

            page.wait_for_selector(SELECTORS["FLIGHT_RESULT_CARD"], timeout=90000)
            page.wait_for_timeout(2000)  
            print("Flight results visible.")

            page.evaluate("document.querySelector('#tabOnward').scrollIntoView()")
            page.wait_for_timeout(1000)

            flight_cards = page.locator(SELECTORS["FLIGHT_RESULT_CARD"])
            count = flight_cards.count()
            print(f"Found {count} flight cards.")

            for i in range(count):
                card = flight_cards.nth(i)
                try:
                    airline = card.locator("p.h6.responsive-bold.mb-0.ng-binding:visible").first.text_content().strip()
                    flight_number = card.locator("p.mb-0.d-inline.d-lg-block.ng-binding:visible").first.text_content().strip()
                    origin = card.locator("div.col-4.col-md-3.text-right.p-0 span.h6.font-weight-600.mb-0.text-nowrap.text-extra-dark.ng-binding").first.text_content().strip()
                    destination = card.locator("div.col-4.col-md-3.text-left.p-0 span.h6.font-weight-600.text-extra-dark.mb-0.text-nowrap.ng-binding").first.text_content().strip()
                    arrival = card.locator("div.col-4.col-md-3.text-right.p-0 span:nth-child(1) span:nth-child(2)").first.text_content().strip()                    
                    departure = card.locator("div.col-4.col-md-3.text-left.p-0 span:nth-child(1) span:nth-child(2)").first.text_content().strip()
                    price = card.locator("p.text-gray.roboto_font.mb-0.text-primary.ng-binding.ng-scope.h4").first.text_content().strip()

                    flight_data.append({
                        "airline": airline,
                        "flight_number": flight_number,
                        "origin": origin,
                        "destination": destination,
                        "departure": departure,
                        "arrival": arrival,
                        "price": price,
                        "searchdatetime": search_datetime_utc,
                    })

                except Exception as e:
                    print(f"Could not extract flight {i}: {e}")

        except Exception as e:
            print(f"Error during scraping: {e}")
        finally:
            browser.close()

    return flight_data

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python flight_scraper.py <origin> <destination> <journey_date>")
        sys.exit(1)

    ORIGIN_CITY = sys.argv[1]
    DESTINATION_CITY = sys.argv[2]
    JOURNEY_DATE = sys.argv[3]

    results = scrape_flights(ORIGIN_CITY, DESTINATION_CITY, JOURNEY_DATE)

    OUTPUT_FILE = "flight_results.json"
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)

    print(f"Saved {len(results)} flights to {OUTPUT_FILE}")
