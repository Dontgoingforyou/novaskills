import logging

import gspread

from novaskill.email_parse import EmailRow

logger = logging.getLogger(__name__)

SHEET_TITLE = "Задача 2"
HEADER = ["Время", "Telegram id", "Username", "Email", "Текст"]


def open_task_sheet(sheet_id: str, credentials_file: str):
    client = gspread.service_account(filename=credentials_file)
    worksheet = client.open_by_key(sheet_id).worksheet(SHEET_TITLE)
    ensure_header(worksheet)
    return worksheet


def ensure_header(worksheet) -> None:
    if worksheet.row_values(1):
        return
    worksheet.append_row(HEADER, value_input_option="RAW")


def append_email_rows(worksheet, rows: list[EmailRow]) -> None:
    if not rows:
        return
    worksheet.append_rows(
        [[row.moment, row.telegram_id, row.username, row.email, row.raw_text] for row in rows],
        value_input_option="RAW",
    )
    logger.info("Записано адресов: %s", len(rows))
