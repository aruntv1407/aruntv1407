"""Fetch the public GitHub contribution calendar without a personal access token."""
from __future__ import annotations
import json
from datetime import date
from pathlib import Path
import requests
from bs4 import BeautifulSoup

USERNAME = "aruntv1407"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "contributions.json"
URL = f"https://github.com/users/{USERNAME}/contributions"

def main() -> None:
    response = requests.get(URL, timeout=30, headers={"User-Agent": "profile-heatmap/1.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    days = []
    for cell in soup.select("td.ContributionCalendar-day[data-date]"):
        raw_date = cell.get("data-date")
        try:
            day = date.fromisoformat(raw_date)
            level = max(0, min(4, int(cell.get("data-level", "0"))))
            days.append({"date": day.isoformat(), "level": level})
        except (ValueError, TypeError):
            continue
    if not days:
        raise RuntimeError("No contribution days found; check GitHub's public calendar markup.")
    days.sort(key=lambda item: item["date"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"username": USERNAME, "updated": date.today().isoformat(), "days": days}, indent=2) + "\\n", encoding="utf-8")
    print(f"Saved {len(days)} contribution days.")

if __name__ == "__main__":
    main()
