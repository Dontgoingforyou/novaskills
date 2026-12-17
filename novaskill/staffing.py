import math

AUGUST_HOURS = 48
HOURS_PER_MANAGER = 7
AUGUST_WARM = 176
CONTRACTOR_STAFF = 12
CONTRACTOR_ON_SHIFT = 9.2
SHIFTS_PER_WEEK = 6
DAYS_PER_WEEK = 7
BALANCE_FLOOR = 6
WARM_PAID_RATE = 0.07
HOT_PAID_RATE = 0.43
WARM_STAGE_RATES = {"dialog": 0.64, "order": 0.18, "paid": WARM_PAID_RATE}
HOT_STAGE_RATES = {"dialog": 0.82, "order": 0.61, "paid": HOT_PAID_RATE}


def month_hours(warm_contacts: float) -> float:
    return AUGUST_HOURS * warm_contacts / AUGUST_WARM


def required_on_shift(day_hours: float) -> float:
    return day_hours / HOURS_PER_MANAGER


def scheduled_on_shift(day_hours: float) -> int:
    return math.ceil(required_on_shift(day_hours))


def headcount_six_shifts(day_hours: float) -> int:
    return int(day_hours / SHIFTS_PER_WEEK)


def headcount_5_2(day_hours: float) -> int:
    return math.ceil(day_hours / 5)


def attendance_share() -> float:
    # Факт 9,2 против графика 12 × 6 / 7: так видим отпуска и болезни подрядчика.
    scheduled = CONTRACTOR_STAFF * SHIFTS_PER_WEEK / DAYS_PER_WEEK
    return CONTRACTOR_ON_SHIFT / scheduled


def headcount_reserve(day_hours: float) -> int:
    base = day_hours / 5
    return math.ceil(base / attendance_share())


def shift_status(day_hours: float, managers: float) -> str:
    if managers <= 0:
        raise ValueError("В смене должен быть хотя бы один человек")
    load = day_hours / managers
    if load > HOURS_PER_MANAGER:
        return "дефицит"
    if load >= BALANCE_FLOOR:
        return "баланс"
    return "резерв"


def paid_counts(warm_contacts: float, hot_contacts: float) -> tuple[float, float]:
    return warm_contacts * WARM_PAID_RATE, hot_contacts * HOT_PAID_RATE


def launch_on_shift(contacts: float) -> float:
    return required_on_shift(month_hours(contacts))
