## ⚙️ Setup & Usage

### 🧩 Install Dependencies
```bash
pip install pandas
pip install playwright
pip install fastapi
pip install uvicorn
pip install requests
pip install beautifulsoup4
pip install cerebras-cloud-sdk
```

>Run the following after installing Playwright to download required browser binaries:
```bash
playwright install
```

---

### 🎯 Example Selector (Playwright)

**1.** Open the target website (e.g., [https://www.budgetticket.in](https://www.budgetticket.in))  
**2.** Right-click on the element you want to automate/scrape (e.g., a flight card or input field)  
**3.** Select **“Inspect”** to open the browser DevTools.  
**4.** In the **Elements** panel, right-click the highlighted HTML element.  
**5.** Hover over **“Copy” → “Copy selector”**.  
**6.** Paste the copied selector into your Python script.  


#### 🧩 Example selector copied from BudgetTicket flight results
```python
FLIGHT_RESULT_CARD = "#tabOnward div.row.mt-0 > div > div"

# Use the selector in Playwright to interact or extract data:
flight_cards = page.locator(FLIGHT_RESULT_CARD)
print(f"Total flight cards found: {flight_cards.count()}")

```

---
### 🌐 Flight Search API

**Endpoint:** `GET /flight-search`

**Query Parameters:**
- `origin` – Origin city (required)
- `destination` – Destination city (required)
- `date` – Journey date in `YYYY-MM-DD` format (required)

**Example Request:**
```bash
http://127.0.0.1:8000/flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-10
```

**Example Response:**
```
{
  "results": [
    {
      "airline": "Indigo",
      "flight_number": "6E-2062",
      "departure": "06:30",
      "arrival": "08:45",
      "price": "₹4500",
      "origin": "bangalore",
      "destination": "delhi",
      "searchdatetime": "2025-11-09T12:00:00Z"
    }
  ]
}
```
---

### 🌐 Headers for Cerebras analysis
```python
headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/121.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
}
```
The custom HTTP headers (like User-Agent, Accept, and Accept-Language) make the request look like it’s coming from a real browser.
This helps avoid being blocked or served incomplete pages by sites such as Wikipedia, BBC, or CNN.

