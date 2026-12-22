"""HTML and plain-text email template formatting for the daily digest."""

from __future__ import annotations

from datetime import date
import html

from daily_digest.fetchers import NewsItem, QuoteData, WeatherData


def render_digest_html(
    news: list[NewsItem],
    weather: WeatherData,
    quote: QuoteData,
    digest_date: date | None = None,
) -> str:
    """Render news, weather, and quote into a clean responsive HTML email."""
    today_str = (digest_date or date.today()).strftime("%A, %B %d, %Y")

    news_rows = []
    for idx, item in enumerate(news, start=1):
        title = html.escape(item.title)
        source = html.escape(item.source)
        url = html.escape(item.url, quote=True)
        news_rows.append(
            f"""
            <tr>
              <td style="padding: 12px 0; border-bottom: 1px solid #e5e7eb;">
                <div style="font-size: 15px; font-weight: 600; color: #111827; line-height: 1.4;">
                  {idx}. <a href="{url}" style="color: #1d4ed8; text-decoration: none;">{title}</a>
                </div>
                <div style="font-size: 12px; color: #6b7280; margin-top: 4px;">
                  Source: {source}
                </div>
              </td>
            </tr>
            """
        )

    news_html = "\n".join(news_rows) if news_rows else (
        '<tr><td style="padding: 12px 0; color: #6b7280;">No headlines available today.</td></tr>'
    )

    high_low = ""
    if weather.high_c is not None and weather.low_c is not None:
        high_low = f" &bull; High: {weather.high_c:.1f}&deg;C / Low: {weather.low_c:.1f}&deg;C"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Daily Digest - {html.escape(today_str)}</title>
</head>
<body style="margin: 0; padding: 0; background-color: #f3f4f6; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #f3f4f6; padding: 24px 12px;">
    <tr>
      <td align="center">
        <table role="presentation" width="600" cellspacing="0" cellpadding="0" style="max-width: 600px; width: 100%; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);">
          <!-- Header -->
          <tr>
            <td style="background: linear-gradient(135deg, #1e3a8a, #2563eb); padding: 28px 32px; color: #ffffff;">
              <div style="font-size: 12px; text-transform: uppercase; letter-spacing: 1.2px; opacity: 0.85;">Automated Daily Digest</div>
              <h1 style="margin: 6px 0 0; font-size: 24px; font-weight: 700;">{html.escape(today_str)}</h1>
            </td>
          </tr>

          <!-- Weather Section -->
          <tr>
            <td style="padding: 24px 32px 16px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #eff6ff; border-radius: 8px; padding: 16px 20px;">
                <tr>
                  <td>
                    <div style="font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px; color: #1d4ed8;">
                      Weather &mdash; {html.escape(weather.city)}
                    </div>
                    <div style="font-size: 28px; font-weight: 700; color: #111827; margin-top: 6px;">
                      {weather.temperature_c:.1f}&deg;C
                      <span style="font-size: 16px; font-weight: 500; color: #374151;">({html.escape(weather.condition)})</span>
                    </div>
                    <div style="font-size: 13px; color: #4b5563; margin-top: 4px;">
                      Wind: {weather.windspeed_kmh:.1f} km/h{high_low}
                    </div>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Quote Section -->
          <tr>
            <td style="padding: 8px 32px 16px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border-left: 4px solid #2563eb; background-color: #f9fafb; padding: 14px 18px; border-radius: 0 8px 8px 0;">
                <tr>
                  <td>
                    <div style="font-size: 15px; font-style: italic; color: #1f2937; line-height: 1.5;">
                      &ldquo;{html.escape(quote.text)}&rdquo;
                    </div>
                    <div style="font-size: 13px; font-weight: 600; color: #4b5563; margin-top: 6px;">
                      &mdash; {html.escape(quote.author)}
                    </div>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- News Section -->
          <tr>
            <td style="padding: 8px 32px 28px;">
              <h2 style="margin: 0 0 8px; font-size: 16px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: #111827;">
                Top Headlines
              </h2>
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0">
                {news_html}
              </table>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background-color: #f9fafb; padding: 16px 32px; text-align: center; font-size: 12px; color: #6b7280; border-top: 1px solid #e5e7eb;">
              Sent automatically by your Daily Digest tool.
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


def render_digest_text(
    news: list[NewsItem],
    weather: WeatherData,
    quote: QuoteData,
    digest_date: date | None = None,
) -> str:
    """Render a plain-text fallback version of the daily digest."""
    today_str = (digest_date or date.today()).strftime("%A, %B %d, %Y")
    lines = [
        f"DAILY DIGEST - {today_str}",
        "=" * 40,
        "",
        f"WEATHER ({weather.city}): {weather.temperature_c:.1f}C, {weather.condition}, Wind {weather.windspeed_kmh:.1f} km/h",
        "",
        f'QUOTE: "{quote.text}" -- {quote.author}',
        "",
        "TOP HEADLINES:",
    ]
    for idx, item in enumerate(news, start=1):
        lines.append(f"  {idx}. {item.title} [{item.source}]")
        lines.append(f"     {item.url}")
    return "\n".join(lines)
