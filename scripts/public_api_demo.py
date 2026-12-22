"""Make 3 calls to public APIs (Weather, News, Jokes) and parse the JSON responses."""

from __future__ import annotations

import argparse
import json
from typing import Any
import urllib.error
import urllib.request


TIMEOUT_SECONDS = 15


def get_json(url: str) -> Any:
    """Fetch a URL and parse its JSON payload."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "PublicAPIDemo/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return json.loads(response.read().decode(charset))


def call_weather_api(latitude: float = 51.5072, longitude: float = -0.1276) -> dict[str, Any]:
    """Call 1: Open-Meteo current weather API."""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}&current_weather=true"
    )
    payload = get_json(url)
    current = payload.get("current_weather", {})
    return {
        "api": "Open-Meteo Weather",
        "latitude": payload.get("latitude"),
        "longitude": payload.get("longitude"),
        "temperature_c": current.get("temperature"),
        "windspeed_kmh": current.get("windspeed"),
        "time": current.get("time"),
    }


def call_news_api(limit: int = 3) -> dict[str, Any]:
    """Call 2: Hacker News front-page stories via Algolia public API."""
    url = f"https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage={limit}"
    payload = get_json(url)
    stories = [
        {
            "title": hit.get("title"),
            "author": hit.get("author"),
            "points": hit.get("points"),
            "url": hit.get("url")
            or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
        }
        for hit in payload.get("hits", [])[:limit]
    ]
    return {
        "api": "Hacker News (Algolia)",
        "count": len(stories),
        "stories": stories,
    }


def call_joke_api() -> dict[str, Any]:
    """Call 3: Official Joke API (random programming joke)."""
    url = "https://official-joke-api.appspot.com/jokes/programming/random"
    payload = get_json(url)
    joke = payload[0] if isinstance(payload, list) and payload else payload
    return {
        "api": "Official Joke API",
        "type": joke.get("type"),
        "setup": joke.get("setup"),
        "punchline": joke.get("punchline"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Make 3 public API calls (weather, news, joke) and parse JSON."
    )
    parser.add_argument("--json", action="store_true", help="Print combined JSON output")
    args = parser.parse_args()

    results = {
        "weather": call_weather_api(),
        "news": call_news_api(),
        "joke": call_joke_api(),
    }

    if args.json:
        print(json.dumps(results, indent=2))
        return 0

    w = results["weather"]
    print(f"1. {w['api']}: {w['temperature_c']}°C, wind {w['windspeed_kmh']} km/h (at {w['time']})")

    n = results["news"]
    print(f"\n2. {n['api']} (Top {n['count']}):")
    for idx, story in enumerate(n["stories"], start=1):
        print(f"   {idx}. {story['title']} ({story['points']} pts)")

    j = results["joke"]
    print(f"\n3. {j['api']}:")
    print(f"   Q: {j['setup']}")
    print(f"   A: {j['punchline']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.URLError as exc:
        print(f"Network error while calling public API: {exc}")
        raise SystemExit(1)
