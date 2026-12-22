"""SMTP email delivery using Python's built-in smtplib."""

from __future__ import annotations

from dataclasses import dataclass
from email.message import EmailMessage
import os
import smtplib
import ssl


@dataclass(frozen=True)
class SmtpConfig:
    """SMTP connection and message routing settings."""

    host: str
    port: int
    username: str
    password: str
    sender: str
    recipient: str

    @classmethod
    def from_env(cls) -> "SmtpConfig":
        """Load SMTP settings from environment variables."""
        host = os.getenv("SMTP_HOST", "").strip()
        port_raw = os.getenv("SMTP_PORT", "587").strip()
        username = os.getenv("SMTP_USER", "").strip()
        password = os.getenv("SMTP_PASSWORD", "").strip()
        sender = os.getenv("EMAIL_FROM", username).strip()
        recipient = os.getenv("EMAIL_TO", "").strip()

        missing = [
            name
            for name, val in [
                ("SMTP_HOST", host),
                ("SMTP_USER", username),
                ("SMTP_PASSWORD", password),
                ("EMAIL_TO", recipient),
            ]
            if not val
        ]
        if missing:
            raise ValueError(
                f"Missing required SMTP environment variables: {', '.join(missing)}"
            )

        return cls(
            host=host,
            port=int(port_raw),
            username=username,
            password=password,
            sender=sender or username,
            recipient=recipient,
        )


def send_html_email(
    config: SmtpConfig,
    subject: str,
    html_body: str,
    text_body: str,
) -> None:
    """Send an HTML email with a plain-text alternative using STARTTLS."""
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = config.sender
    msg["To"] = config.recipient
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    context = ssl.create_default_context()
    with smtplib.SMTP(config.host, config.port, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(config.username, config.password)
        server.send_message(msg)
