"""Optional, TLS-only mail transport for Lunex account recovery."""

import os
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage
from urllib.parse import urlsplit


@dataclass(frozen=True)
class ResetMailer:
    origin: str
    host: str
    port: int
    sender: str
    username: str
    password: str

    def send(self, recipient: str, key: str | None = None) -> None:
        message = EmailMessage()
        message["From"] = self.sender
        message["To"] = recipient
        if key:
            message["Subject"] = "Reset your Lunex.ai password"
            message.set_content(
                "A password reset was requested for your Lunex.ai account.\n\n"
                f"{self.origin}/reset-password#{key}\n\n"
                "This private link is valid once for 30 minutes. If you did not request it, ignore this email."
            )
        else:
            message["Subject"] = "Your Lunex.ai password was changed"
            message.set_content(
                "The password for your Lunex.ai account was reset and all existing sessions were signed out.\n\n"
                "If you did not make this change, contact your Lunex.ai installation administrator."
            )
        with smtplib.SMTP_SSL(self.host, self.port, timeout=10, context=ssl.create_default_context()) as server:
            if self.username:
                server.login(self.username, self.password)
            server.send_message(message)


def reset_mailer() -> ResetMailer | None:
    origin = os.getenv("LUNEX_ORIGIN", "").rstrip("/")
    host = os.getenv("LUNEX_SMTP_HOST", "")
    sender = os.getenv("LUNEX_MAIL_FROM", "")
    username = os.getenv("LUNEX_SMTP_USERNAME", "")
    password = os.getenv("LUNEX_SMTP_PASSWORD", "")
    try:
        url = urlsplit(origin)
        origin_port = url.port
        port = int(os.getenv("LUNEX_SMTP_PORT", "465"))
    except ValueError:
        return None
    if (url.scheme != "https" or not url.hostname or origin_port == 0 or url.username or url.password or url.path or url.query
            or url.fragment or not host or not sender or not 1 <= port <= 65535
            or bool(username) != bool(password)):
        return None
    return ResetMailer(origin, host, port, sender, username, password)
