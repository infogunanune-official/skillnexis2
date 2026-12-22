"""CLI entry point for the automated daily digest tool."""

from __future__ import annotations

import argparse
from datetime import date
import os
from pathlib import Path

from daily_digest.fetchers import (
    fetch_motivational_quote,
    fetch_top_news,
    fetch_weather,
)
from daily_digest.mailer import SmtpConfig, send_html_email
from daily_digest.template import render_digest_html, render_digest_text


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE pairs from a .env file if present."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch news, weather, and a quote, then send an HTML digest email."
    )
    parser.add_argument(
        "--city",
        default=os.getenv("DIGEST_CITY", "New York"),
        help="City display name for weather",
    )
    parser.add_argument(
        "--lat",
        type=float,
        default=float(os.getenv("DIGEST_LAT", "40.7128")),
        help="Latitude for weather lookup",
    )
    parser.add_argument(
        "--lon",
        type=float,
        default=float(os.getenv("DIGEST_LON", "-74.0060")),
        help="Longitude for weather lookup",
    )
    parser.add_argument(
        "--news-limit",
        type=int,
        default=5,
        help="Number of top news headlines to include",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Render HTML preview to output/digest_preview.html without sending email",
    )
    parser.add_argument(
        "--preview-path",
        type=Path,
        default=Path("output/digest_preview.html"),
        help="Path to write HTML preview when --dry-run is set",
    )
    return parser.parse_args()


def main() -> int:
    _load_dotenv(Path(".env"))
    args = parse_args()

    news = fetch_top_news(limit=args.news_limit)
    weather = fetch_weather(city=args.city, latitude=args.lat, longitude=args.lon)
    quote = fetch_motivational_quote()

    today = date.today()
    html_body = render_digest_html(news, weather, quote, digest_date=today)
    text_body = render_digest_text(news, weather, quote, digest_date=today)
    subject = f"Daily Digest — {today.strftime('%b %d, %Y')}"

    if args.dry_run:
        args.preview_path.parent.mkdir(parents=True, exist_ok=True)
        args.preview_path.write_text(html_body, encoding="utf-8")
        print(f"Dry run complete. Preview saved to: {args.preview_path}")
        return 0

    config = SmtpConfig.from_env()
    send_html_email(config=config, subject=subject, html_body=html_body, text_body=text_body)
    print(f"Daily digest sent to {config.recipient}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
