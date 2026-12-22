"""API clients for fetching news, weather, and motivational quotes."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from typing import Any
import urllib.error
import urllib.parse
import urllib.request


DEFAULT_TIMEOUT = 15


@dataclass(frozen=True)
class NewsItem:
    """Represents a single news headline."""

    title: str
    source: str
    url: str


@dataclass(frozen=True)
class WeatherData:
    """Represents current weather and daily forecast."""

    city: str
    temperature_c: float
    windspeed_kmh: float
    condition: str
    high_c: float | None = None
    low_c: float | None = None


@dataclass(frozen=True)
class QuoteData:
    """Represents a motivational quote."""

    text: str
    author: str


WMO_WEATHER_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


def _fetch_json(url: str, headers: dict[str, str] | None = None) -> Any:
    """Perform an HTTP GET request and parse the JSON response."""
    req_headers = {"User-Agent": "DailyDigestBot/1.0"}
    if headers:
        req_headers.update(headers)
    request = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(request, timeout=DEFAULT_TIMEOUT) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return json.loads(response.read().decode(charset))


def fetch_top_news(limit: int = 5, api_key: str | None = None) -> list[NewsItem]:
    """Fetch top news headlines from NewsAPI (if key provided) or Hacker News."""
    key = api_key or os.getenv("NEWS_API_KEY", "").strip()
    if key:
        params = urllib.parse.urlencode(
            {"country": "us", "pageSize": limit, "apiKey": key}
        )
        data = _fetch_json(f"https://newsapi.org/v2/top-headlines?{params}")
        articles = data.get("articles", [])[:limit]
        return [
            NewsItem(
                title=article.get("title") or "Untitled",
                source=(article.get("source") or {}).get("name") or "NewsAPI",
                url=article.get("url") or "#",
            )
            for article in articles
        ]

    # Public no-key fallback: Hacker News front page via Algolia API
    data = _fetch_json(
        f"https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage={limit}"
    )
    hits = data.get("hits", [])[:limit]
    return [
        NewsItem(
            title=hit.get("title") or "Untitled",
            source="Hacker News",
            url=hit.get("url")
            or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
        )
        for hit in hits
    ]


def fetch_weather(city: str, latitude: float, longitude: float) -> WeatherData:
    """Fetch current weather and daily high/low from Open-Meteo."""
    params = urllib.parse.urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "daily": "temperature_2m_max,temperature_2m_min",
            "timezone": "auto",
        }
    )
    data = _fetch_json(f"https://api.open-meteo.com/v1/forecast?{params}")
    current = data.get("current_weather", {})
    daily = data.get("daily", {})

    code = int(current.get("weathercode", -1))
    condition = WMO_WEATHER_CODES.get(code, f"Weather code {code}")
    highs = daily.get("temperature_2m_max") or []
    lows = daily.get("temperature_2m_min") or []

    return WeatherData(
        city=city,
        temperature_c=float(current.get("temperature", 0.0)),
        windspeed_kmh=float(current.get("windspeed", 0.0)),
        condition=condition,
        high_c=float(highs[0]) if highs else None,
        low_c=float(lows[0]) if lows else None,
    )


def fetch_motivational_quote() -> QuoteData:
    """Fetch a daily motivational quote with fallback."""
    try:
        data = _fetch_json("https://zenquotes.io/api/today")
        if isinstance(data, list) and data:
            item = data[0]
            return QuoteData(
                text=item.get("q", "").strip(),
                author=item.get("a", "Unknown").strip(),
            )
    except (urllib.error.URLError, json.JSONDecodeError, KeyError, ValueError):
        pass

    data = _fetch_json("https://dummyjson.com/quotes/random")
    return QuoteData(
        text=data.get("quote", "Stay curious and keep building.").strip(),
        author=data.get("author", "Unknown").strip(),
    )
