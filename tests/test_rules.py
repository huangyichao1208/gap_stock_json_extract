import pytest

from earnings_sources import ExpressSource, ForecastSource, ReportSource
from gap_rules import detect_gap, find_announcement_index
from mock_data import bars, express, forecast, report
from report_period import ReportPeriod


@pytest.mark.parametrize("quarter, expected", [
    (1, "20260331"), (2, "20260630"), (3, "20260930"), (4, "20261231"),
])
def test_period_date(quarter, expected):
    assert ReportPeriod(2026, quarter).date_text() == expected


def test_period_rejects_unknown_quarter():
    with pytest.raises(ValueError):
        ReportPeriod(2026, 5)


def test_forecast_rules():
    """Keep growth above 40%, and only the right type and indicator."""
    rows = [
        forecast("600001", "A", 40.1),
        forecast("600001", "A", 90.0),
        forecast("600002", "B", 40.0),
        forecast("600003", "C", float("nan")),
        forecast("600004", "D", 90.0, kind="扭亏"),
        forecast("600005", "E", 90.0, indicator="营业收入"),
    ]
    assert ForecastSource().select(rows) == [
        {"股票代码": "600001", "股票简称": "A", "公告日期": "2026-10-14"},
    ]


@pytest.mark.parametrize("source, make_row, day", [
    (ExpressSource(), express, "2026-10-21"),
    (ReportSource(), report, "2026-10-28"),
])
def test_express_and_report_rules(source, make_row, day):
    """Growth above 40% counts only when the company makes a profit."""
    rows = [
        make_row("600001", "A", 40.1),
        make_row("600002", "B", 40.0),
        make_row("600003", "C", 90.0, profit=-1.0),
        make_row("600004", "D", 90.0, profit=0.0),
        make_row("600005", "E", float("nan")),
        make_row("600006", "F", 90.0, profit=float("nan")),
    ]
    assert source.select(rows) == [
        {"股票代码": "600001", "股票简称": "A", "公告日期": day},
    ]


def test_index_uses_last_trading_day_before_a_weekend():
    days = bars(("2026-10-16", "1", "1"), ("2026-10-19", "1", "1"))
    assert find_announcement_index(days, "2026-10-17") == 0
    assert find_announcement_index(days, "2026-10-19") == 1
    assert find_announcement_index(days, "2026-10-01") is None
    assert find_announcement_index([], "2026-10-17") is None


@pytest.mark.parametrize("low, expected", [
    ("10.29", None), ("10.30", 0.03), ("10.50", 0.05), ("9.00", None),
])
def test_gap_is_at_least_three_percent(low, expected):
    days = bars(("2026-10-14", "9.80", "10.00"), ("2026-10-15", low, "11.00"))
    assert detect_gap(days, 0) == expected


@pytest.mark.parametrize("friday_low, monday_low, expected", [
    ("10.10", "11.00", 0.048),  # Monday against Friday: 11.00 / 10.50
    ("10.40", "10.40", 0.04),   # Friday against Thursday: 10.40 / 10.00
    ("10.10", "10.40", None),
])
def test_weekend_announcement_accepts_either_gap(friday_low, monday_low, expected):
    days = bars(
        ("2026-10-15", "9.80", "10.00"),
        ("2026-10-16", friday_low, "10.50"),
        ("2026-10-19", monday_low, "11.50"),
    )
    index = find_announcement_index(days, "2026-10-17")
    assert detect_gap(days, index) == expected


def test_first_day_is_not_compared_with_last_day():
    """bars[-1] is the last day in Python, so day 0 has no previous day."""
    days = bars(("2026-10-14", "20.00", "21.00"), ("2026-10-15", "9.00", "10.00"))
    assert detect_gap(days, 0) is None
