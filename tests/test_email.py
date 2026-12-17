from novaskill.email_parse import IncomingMessage, rows_from_message


def test_text_without_email_makes_no_row():
    message = IncomingMessage("2026-08-01 18:40", 1, "anna", "Привет, это не адрес")
    assert rows_from_message(message) == []


def test_known_email_is_in_the_row():
    message = IncomingMessage(
        "2026-08-01 18:40",
        7,
        "anna",
        "Пришлите sales@novaskill.test, пожалуйста",
    )
    rows = rows_from_message(message)
    assert [row.email for row in rows] == ["sales@novaskill.test"]
    assert rows[0].raw_text == message.text
    assert rows[0].telegram_id == 7


def test_each_email_gets_its_own_row():
    message = IncomingMessage(
        "2026-08-01 18:40",
        7,
        "anna",
        "sales@novaskill.test и lead@novaskill.test",
    )
    assert [row.email for row in rows_from_message(message)] == [
        "sales@novaskill.test",
        "lead@novaskill.test",
    ]
