from novaskill.staffing import (
    AUGUST_HOURS,
    HOT_STAGE_RATES,
    WARM_STAGE_RATES,
    headcount_5_2,
    headcount_reserve,
    headcount_six_shifts,
    launch_on_shift,
    month_hours,
    required_on_shift,
    scheduled_on_shift,
    shift_status,
)

MONTHS = (
    {"id": "june", "label": "Июнь", "warm": 92, "hot": 9},
    {"id": "july", "label": "Июль", "warm": 127, "hot": 14},
    {"id": "august", "label": "Август", "warm": 176, "hot": 18},
)
SLIDER_VALUES = [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 9.2]
STAGE_LABELS = (
    ("dialog", "Начали диалог"),
    ("order", "Оформили заказ или внесли деньги"),
    ("paid", "Полностью оплатили за 14 дней"),
)
RECOMMENDATION = (
    "Переходить к своему отделу стоит. Тёплый поток вырос с 92 до 176 контактов в день, "
    "горячие заявки удвоились с 9 до 18, и 64% контактов приходит с 18:30 до 22:30. "
    "У подрядчика 12 человек и 9,2 в смене: по часам это резерв, но медиана первого касания "
    "8 ч 40 мин, за 15 минут отвечают 6%, а на 65% сообщений сначала отвечает только автоматика. "
    "Свой отдел закрывает вечер сменой из 7 человек при потребности 6,9: база на графике 5/2 — 10, "
    "с резервом на отпуска и болезни — 11. Пики запуска, около 16 человек на средний день "
    "и около 27 на пик 690, длятся 2 дня и закрываются временным усилением."
)


def format_number(value: float) -> str:
    rounded = round(float(value), 1)
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.1f}".replace(".", ",")


def _stage_view(volume: int, rates: dict[str, float]) -> dict[str, str]:
    view = {}
    for key, _label in STAGE_LABELS:
        view[f"{key}_rate"] = format_number(rates[key] * 100)
        view[f"{key}_count"] = format_number(volume * rates[key])
        view[f"{key}_width"] = f"{format_number(rates[key] * 100)}%"
    return view


def _loads(day_hours: float) -> dict[str, dict[str, str]]:
    loads = {}
    for managers in SLIDER_VALUES:
        key = format_number(managers)
        loads[key] = {
            "hours": format_number(day_hours / managers),
            "status": shift_status(day_hours, managers),
        }
    return loads


def _month_view(month: dict[str, int | str], peak_warm: int) -> dict:
    warm = int(month["warm"])
    hot = int(month["hot"])
    hours = month_hours(warm)
    return {
        "id": month["id"],
        "label": month["label"],
        "warm": format_number(warm),
        "hot": format_number(hot),
        "hours": format_number(hours),
        "on_shift": format_number(required_on_shift(hours)),
        "bar_percent": f"{round(warm / peak_warm * 100)}%",
        "hot_per_warm": format_number(warm / hot),
        "funnel": {
            "warm": _stage_view(warm, WARM_STAGE_RATES),
            "hot": _stage_view(hot, HOT_STAGE_RATES),
        },
        "loads": _loads(hours),
    }


def build_report() -> dict:
    peak_warm = max(int(month["warm"]) for month in MONTHS)
    return {
        "decision": {
            "title": "Переходить к своему отделу",
            "on_shift_need": format_number(required_on_shift(AUGUST_HOURS)),
            "on_shift_scheduled": format_number(scheduled_on_shift(AUGUST_HOURS)),
            "base_5_2": format_number(headcount_5_2(AUGUST_HOURS)),
            "reserve": format_number(headcount_reserve(AUGUST_HOURS)),
            "six_shifts": format_number(headcount_six_shifts(AUGUST_HOURS)),
        },
        "months": [_month_view(month, peak_warm) for month in MONTHS],
        "default_month": "august",
        "slider": {"min": 4, "max": 16, "contractor": format_number(9.2)},
        "evening": {"share": "64", "window": "18:30–22:30", "days": "7", "peak_days": "2"},
        "speed": {
            "first_touch": "8 ч 40 мин",
            "within_15_min": "6",
            "within_3_hours": "34",
            "automation": "65",
        },
        "contractor": {
            "staff": "12",
            "on_shift": "9,2",
            "calls": "96",
            "messages": "118",
            "phone_minutes": "128",
            "activity": "6,2",
        },
        "launch": {
            "average_contacts": "420",
            "average_on_shift": format_number(round(launch_on_shift(420))),
            "peak_contacts": "690",
            "peak_on_shift": format_number(round(launch_on_shift(690))),
            "peak_hot": "86",
        },
        "recommendation": RECOMMENDATION,
    }
