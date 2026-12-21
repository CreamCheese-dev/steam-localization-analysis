"""Pull games and details from the SteamSpy public API."""
import json
from pathlib import Path

from src.scrapers.polite import fetch

API = "https://steamspy.com/api.php"
OUT = Path("data/raw/steamspy_details.json")


def fetch_all_page(page):
    return json.loads(fetch(API, {"request": "all", "page": page}, delay=61))


def fetch_details(appid):
    return json.loads(fetch(API, {"request": "appdetails", "appid": appid}, delay=1.5))


def pick_games(pages=2, max_games=500, min_reviews=50):
    games = {}
    for page in range(pages):
        games.update(fetch_all_page(page))
    rated = [g for g in games.values() if g["positive"] + g["negative"] >= min_reviews]
    rated.sort(key=lambda g: g["positive"] + g["negative"], reverse=True)
    return rated[:max_games]


def main():
    selected = pick_games()
    print(f"Selected {len(selected)} games")
    details = []
    for i, g in enumerate(selected, 1):
        details.append(fetch_details(g["appid"]))
        if i % 25 == 0:
            print(f"{i}/{len(selected)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(details), encoding="utf-8")
    print(f"Saved {len(details)} games to {OUT}")


if __name__ == "__main__":
    main()