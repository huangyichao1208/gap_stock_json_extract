"""Check how the real classes use AKShare and BaoStock, without the network."""

from types import SimpleNamespace

import pandas as pd
import pytest

import price_client
from earnings_sources import ExpressSource, ForecastSource, ReportSource
from mock_data import MockExpressSource, MockForecastSource, MockReportSource
from price_client import BaoStockClient, add_exchange
from report_period import ReportPeriod


class FakeResult:
    """Behave like a BaoStock result."""

    fields = ["date", "low", "high"]

    def __init__(self, rows=(), error_code="0"):
        self.rows = list(rows)
        self.error_code = error_code
        self.error_msg = "example message"

    def next(self):
        return bool(self.rows)

    def get_row_data(self):
        return self.rows.pop(0)


@pytest.fixture
def baostock(monkeypatch):
    """Replace BaoStock. Each query returns the next result in the list."""
    fake = SimpleNamespace(logins=0, queries=[], results=[])

    def login():
        fake.logins += 1
        return FakeResult()

    def query(code, fields, **options):
        fake.queries.append((code, options["start_date"], options["end_date"]))
        return fake.results.pop(0)

    monkeypatch.setattr(price_client.bs, "login", login)
    monkeypatch.setattr(price_client.bs, "query_history_k_data_plus", query)
    return fake


@pytest.mark.parametrize("source, api, mock, count, first_date", [
    (ForecastSource(), "stock_yjyg_em", MockForecastSource, 4, "2026-10-14"),
    (ExpressSource(), "stock_yjkb_em", MockExpressSource, 3, "2026-10-21"),
    (ReportSource(), "stock_yjbb_em", MockReportSource, 3, "2026-10-28"),
])
def test_akshare_fetch(source, api, mock, count, first_date, monkeypatch):
    """Ask for the right quarter and turn the table into rows that select() accepts."""
    dates = []

    def fake_api(date):
        dates.append(date)
        return pd.DataFrame(mock.ROWS)

    monkeypatch.setattr(f"earnings_sources.ak.{api}", fake_api)
    stocks = source.select(source.fetch(ReportPeriod(2026, 3)))
    assert dates == ["20260930"]
    assert len(stocks) == count
    assert stocks[0]["公告日期"] == first_date


@pytest.mark.parametrize("code, expected", [
    ("600000", "sh.600000"), ("688004", "sh.688004"),
    ("000002", "sz.000002"), ("301536", "sz.301536"),
    ("920306", None), ("200570", None),
])
def test_exchange(code, expected):
    assert add_exchange(code) == expected


def test_prices(baostock):
    """Log in once and query 10 days on each side."""
    baostock.results = [FakeResult([["2026-12-24", "10.7800", "10.9500"]]), FakeResult()]
    client = BaoStockClient()
    assert client.get_daily("920306", "2026-12-24") == []
    assert baostock.logins == 0  # No query, so no login
    assert client.get_daily("600000", "2026-12-24") == [
        {"date": "2026-12-24", "low": "10.7800", "high": "10.9500"},
    ]
    assert client.get_daily("301661", "2026-08-02") == []
    assert baostock.logins == 1
    assert baostock.queries[0] == ("sh.600000", "2026-12-14", "2027-01-03")
    assert len(baostock.queries) == 2


def test_one_bad_query_is_not_a_lost_connection(baostock):
    baostock.results = [FakeResult(error_code="10004011")]
    with pytest.raises(RuntimeError, match="10004011"):
        BaoStockClient().get_daily("600000", "2026-12-24")


def test_lost_connection_logs_in_again(baostock):
    row = ["2026-12-24", "10.7800", "10.9500"]
    baostock.results = [FakeResult(error_code="10002007"), FakeResult([row])]
    assert len(BaoStockClient().get_daily("600000", "2026-12-24")) == 1
    assert baostock.logins == 2

    baostock.results = [FakeResult(error_code="10002007"), FakeResult(error_code="10002007")]
    with pytest.raises(ConnectionError):
        BaoStockClient().get_daily("600000", "2026-12-24")


def test_failed_login(monkeypatch):
    monkeypatch.setattr(price_client.bs, "login", lambda: FakeResult(error_code="10002007"))
    with pytest.raises(ConnectionError):
        BaoStockClient().get_daily("600000", "2026-12-24")
