import re
from dataclasses import dataclass

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


@dataclass(frozen=True)
class IncomingMessage:
    moment: str
    telegram_id: int
    username: str
    text: str


@dataclass(frozen=True)
class EmailRow:
    moment: str
    telegram_id: int
    username: str
    email: str
    raw_text: str


def extract_emails(text: str) -> list[str]:
    return EMAIL_PATTERN.findall(text)


def rows_from_message(message: IncomingMessage) -> list[EmailRow]:
    return [
        EmailRow(
            moment=message.moment,
            telegram_id=message.telegram_id,
            username=message.username,
            email=email,
            raw_text=message.text,
        )
        for email in extract_emails(message.text)
    ]
