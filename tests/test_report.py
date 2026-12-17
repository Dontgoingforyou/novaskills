from novaskill.report import build_report


def _august(report: dict) -> dict:
    return next(month for month in report["months"] if month["id"] == "august")


def test_decision_uses_august_headcount():
    decision = build_report()["decision"]
    assert decision["on_shift_need"] == "6,9"
    assert decision["on_shift_scheduled"] == "7"
    assert decision["base_5_2"] == "10"
    assert decision["reserve"] == "11"
    assert decision["six_shifts"] == "8"


def test_month_hours_are_scaled_before_display():
    months = {month["id"]: month for month in build_report()["months"]}
    assert months["june"]["hours"] == "25,1"
    assert months["july"]["hours"] == "34,6"
    assert months["august"]["hours"] == "48"


def test_report_status_matches_shift_rule():
    loads = _august(build_report())["loads"]
    assert loads["6"]["status"] == "дефицит"
    assert loads["7"]["status"] == "баланс"
    assert loads["9,2"]["status"] == "резерв"


def test_report_keeps_funnel_payments_apart():
    august = _august(build_report())
    assert "paid_total" not in august
    assert august["funnel"]["warm"]["paid_count"] == "12,3"
    assert august["funnel"]["hot"]["paid_count"] == "7,7"


def test_launch_display_stays_outside_reserve():
    report = build_report()
    assert report["launch"]["average_on_shift"] == "16"
    assert report["launch"]["peak_on_shift"] == "27"
    assert report["decision"]["reserve"] == "11"
