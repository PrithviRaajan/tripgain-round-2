from fastapi import FastAPI, Query
import subprocess
import json
import os

app = FastAPI()

@app.get("/run-scraper")
def run_scraper(
    origin: str = Query(...),
    destination: str = Query(...),
    journey_date: str = Query(...)
):
    try:
        script_path = os.path.join(os.getcwd(), "flight_search_automation.py")

        result = subprocess.run(
            ["python", script_path, origin, destination, journey_date],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return {"error": "Scraper failed", "details": result.stderr}

        json_path = os.path.join(os.getcwd(), "flight_results.json")
        if not os.path.exists(json_path):
            return {"error": "JSON output not found"}

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return {"count": len(data), "flights": data}

    except Exception as e:
        return {"error": str(e)}
