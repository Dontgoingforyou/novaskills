import pytest

from novaskill.staffing import (
    headcount_5_2,
    headcount_reserve,
    headcount_six_shifts,
    launch_on_shift,
    month_hours,
    paid_counts,
    required_on_shift,
    scheduled_on_shift,
    shift_status,
)


def test_august_shift_and_headcount():
    assert required_on_shift(48) == pytest.approx(48 / 7)
    assert round(required_on_shift(48), 1) == 6.9
    assert scheduled_on_shift(48) == 7
    assert headcount_six_shifts(48) == 8
    assert headcount_5_2(48) == 10
    assert headcount_reserve(48) == 11


def test_june_and_july_scale_august_hours():
    assert month_hours(92) == pytest.approx(48 * 92 / 176)
    assert month_hours(127) == pytest.approx(48 * 127 / 176)
    assert month_hours(176) == pytest.approx(48)


@pytest.mark.parametrize(
    ("managers", "status"),
    [(6, "дефицит"), (7, "баланс"), (9.2, "резерв")],
)
def test_august_shift_status(managers, status):
    assert shift_status(48, managers) == status


def test_status_keeps_inclusive_edges():
    assert shift_status(7, 1) == "баланс"
    assert shift_status(6, 1) == "баланс"
    assert shift_status(7.1, 1) == "дефицит"
    assert shift_status(5.9, 1) == "резерв"


def test_paid_funnels_stay_separate():
    warm_paid, hot_paid = paid_counts(176, 18)
    assert warm_paid == pytest.approx(176 * 0.07)
    assert hot_paid == pytest.approx(18 * 0.43)
    assert warm_paid != pytest.approx(176 * 0.07 + 18 * 0.43)


def test_launch_is_not_added_to_reserve():
    assert launch_on_shift(420) == pytest.approx(48 * 420 / 176 / 7)
    assert launch_on_shift(690) == pytest.approx(48 * 690 / 176 / 7)
    assert round(launch_on_shift(420)) == 16
    assert round(launch_on_shift(690)) == 27
    assert headcount_reserve(48) == 11
