import logging
import os
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.error import InvalidToken
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from novaskill.email_parse import IncomingMessage, rows_from_message
from novaskill.sheets import append_email_rows, open_task_sheet

logger = logging.getLogger(__name__)

NO_EMAIL_REPLY = "В сообщении нет email. Пришлите адрес, и я добавлю его в таблицу."
SAVE_FAILED_REPLY = "Не удалось сохранить адрес. Попробуйте ещё раз позже."
START_REPLY = "Пришлите email. Я добавлю каждый адрес на лист «Задача 2»."
MOSCOW = ZoneInfo("Europe/Moscow")


@dataclass(frozen=True)
class BotSettings:
    token: str
    sheet_id: str
    credentials_file: str


def load_env(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def read_settings() -> BotSettings:
    token = os.environ.get("BOT_TOKEN", "")
    sheet_id = os.environ.get("GOOGLE_SHEET_ID", "")
    credentials_file = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "")
    if not token or not sheet_id or not credentials_file:
        logger.error("Не заданы BOT_TOKEN, GOOGLE_SHEET_ID или GOOGLE_SERVICE_ACCOUNT_FILE")
        raise SystemExit(1)
    return BotSettings(token, sheet_id, credentials_file)


def saved_reply(emails: list[str]) -> str:
    if len(emails) == 1:
        return f"Адрес сохранён: {emails[0]}"
    return f"Адреса сохранены: {', '.join(emails)}"


def message_moment(update: Update) -> str:
    sent = update.message.date if update.message and update.message.date else datetime.now(MOSCOW)
    if sent.tzinfo is None:
        sent = sent.replace(tzinfo=MOSCOW)
    return sent.astimezone(MOSCOW).strftime("%Y-%m-%d %H:%M")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    await update.message.reply_text(START_REPLY)


async def store_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None or update.effective_user is None:
        return
    text = update.message.text or ""
    user = update.effective_user
    incoming = IncomingMessage(
        moment=message_moment(update),
        telegram_id=user.id,
        username=user.username or "",
        text=text,
    )
    rows = rows_from_message(incoming)
    if not rows:
        logger.warning("Сообщение без адреса, user_id=%s", user.id)
        await update.message.reply_text(NO_EMAIL_REPLY)
        return
    try:
        append_email_rows(context.bot_data["worksheet"], rows)
    except Exception:
        logger.exception("Не удалось записать адрес, user_id=%s", user.id)
        await update.message.reply_text(SAVE_FAILED_REPLY)
        return
    await update.message.reply_text(saved_reply([row.email for row in rows]))


def build_application(settings: BotSettings, worksheet) -> Application:
    application = Application.builder().token(settings.token).build()
    application.bot_data["worksheet"] = worksheet
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, store_email))
    return application


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    load_env()
    settings = read_settings()
    worksheet = open_task_sheet(settings.sheet_id, settings.credentials_file)
    try:
        build_application(settings, worksheet).run_polling()
    except InvalidToken:
        logger.error("Telegram отклонил токен бота")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
