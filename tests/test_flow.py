import json
import sys

import pytest

import main
from gap_stock_repository import GapStockRepository
from gap_stock_service import GapStockService, show_progress
from mock_data import (
    MockExpressSource,
    MockForecastSource,
    MockPriceClient,
    MockReportSource,
    bars,
)


def make_service(folder, source=MockForecastSource):
    """Inject mock objects and a temporary folder."""
    return GapStockService(
        2026, 3, source(), MockPriceClient(), GapStockRepository(folder)
    )


def use_mocks(monkeypatch, folder):
    """Keep the command line tests away from the network and the data folder."""
    monkeypatch.setitem(main.SOURCES, "yg", MockForecastSource)
    monkeypatch.setitem(main.SOURCES, "kb", MockExpressSource)
    monkeypatch.setitem(main.SOURCES, "bg", MockReportSource)
    monkeypatch.setattr(main, "PRICE_CLIENT", MockPriceClient)
    monkeypatch.setattr(main, "OUTPUT_FOLDER", folder)


def test_yg_flow_saves_gap_stocks(tmp_path):
    result = make_service(tmp_path).run()

    assert result["candidates"] == 4
    assert [stock["股票代码"] for stock in result["waiting"]] == ["688004"]
    saved = json.loads((tmp_path / "gapstock_20260930.json").read_text(encoding="utf-8"))
    assert saved == [
        {"股票代码": "600001", "股票简称": "示例次日跳空", "公告日期": "2026-10-14",
         "跳空涨幅": 0.05, "来源": "yg"},
        {"股票代码": "000002", "股票简称": "示例当日跳空", "公告日期": "2026-10-14",
         "跳空涨幅": 0.04, "来源": "yg"},
    ]


def test_second_run_does_not_write(tmp_path, monkeypatch):
    make_service(tmp_path).run()

    def fail(*args, **kwargs):
        raise AssertionError("The file was written again.")

    monkeypatch.setattr("pathlib.Path.write_text", fail)
    assert make_service(tmp_path).run()["new"] == []


def test_waiting_stock_is_compared_the_next_day(tmp_path, monkeypatch):
    """688004 waits for a price, then is found on the next run."""
    assert len(make_service(tmp_path).run()["waiting"]) == 1

    next_day = bars(("2026-10-14", "49.50", "50.50"), ("2026-10-15", "53.00", "54.00"))
    monkeypatch.setitem(MockPriceClient.PRICES, "688004", next_day)
    result = make_service(tmp_path).run()
    assert [stock["股票代码"] for stock in result["new"]] == ["688004"]
    assert result["waiting"] == []


@pytest.mark.parametrize("days", [[], bars(("2026-10-20", "20.00", "21.00"))])
def test_newly_listed_stock_is_skipped(days, tmp_path, monkeypatch):
    """There is no price up to the announcement day, so there is nothing to compare."""
    monkeypatch.setitem(MockPriceClient.PRICES, "688004", days)
    result = make_service(tmp_path).run()
    assert len(result["new"]) == 2
    assert result["waiting"] == []


class BrokenPriceClient(MockPriceClient):
    """Raise an error for one stock and use the mock prices for the others."""

    def __init__(self, code, error):
        self.code = code
        self.error = error

    def get_daily(self, code, announce_date):
        if code == self.code:
            raise self.error
        return super().get_daily(code, announce_date)


def test_one_failed_stock_does_not_stop_the_run(tmp_path):
    service = make_service(tmp_path)
    service.prices = BrokenPriceClient("600001", RuntimeError("bad data"))
    result = service.run()
    assert [stock["股票代码"] for stock in result["new"]] == ["000002"]
    assert [stock["原因"] for stock in result["failed"]] == ["bad data"]
    # Failed stocks are not saved, so the next run finds this one.
    assert [stock["股票代码"] for stock in make_service(tmp_path).run()["new"]] == ["600001"]


def test_lost_connection_keeps_stocks_already_found(tmp_path):
    service = make_service(tmp_path)
    service.prices = BrokenPriceClient("000002", ConnectionError("offline"))
    with pytest.raises(ConnectionError):
        service.run()
    assert service.repository.found_codes(service.period) == {"600001"}


@pytest.mark.parametrize("total, expected", [(49, ""), (50, "\rChecking prices: 50%")])
def test_percentage_starts_at_fifty_stocks(total, expected, capsys):
    show_progress(25, total)
    assert capsys.readouterr().out == expected


class CountingPriceClient(MockPriceClient):
    """Remember which stocks were asked for."""

    def __init__(self):
        self.codes = []

    def get_daily(self, code, announce_date):
        self.codes.append(code)
        return super().get_daily(code, announce_date)


def run_and_count(folder, source=MockForecastSource):
    """Return the codes that one run sent to the price client."""
    service = make_service(folder, source)
    service.prices = CountingPriceClient()
    service.run()
    return service.prices.codes


def test_second_run_only_checks_the_difference(tmp_path):
    """Only the waiting stock is checked again."""
    assert run_and_count(tmp_path) == ["600001", "000002", "300003", "688004"]
    checked = tmp_path / "checked_20260930.json"
    assert json.loads(checked.read_text(encoding="utf-8")) == [
        {"股票代码": "300003", "股票简称": "示例跳空太小", "公告日期": "2026-10-14"},
    ]
    assert run_and_count(tmp_path) == ["688004"]


def test_yg_and_kb_share_the_same_files(tmp_path):
    """kb skips the yg gap stock, but checks 300003 again for its new date."""
    run_and_count(tmp_path)
    assert run_and_count(tmp_path, MockExpressSource) == ["300003", "600010"]

    repository = GapStockRepository(tmp_path)
    period = make_service(tmp_path).period
    sources = {stock["股票代码"]: stock["来源"] for stock in repository.load(period)}
    assert sources == {"600001": "yg", "000002": "yg", "600010": "kb"}

    # Both dates are kept, so neither source checks 300003 a second time.
    assert repository.checked(period) == {
        ("300003", "2026-10-14"), ("300003", "2026-10-21"),
    }
    assert run_and_count(tmp_path) == ["688004"]
    assert run_and_count(tmp_path, MockExpressSource) == []


def test_bg_skips_gap_stocks_from_yg_and_kb(tmp_path):
    run_and_count(tmp_path)
    run_and_count(tmp_path, MockExpressSource)
    assert run_and_count(tmp_path, MockReportSource) == ["600020"]

    service = make_service(tmp_path)
    last = service.repository.load(service.period)[-1]
    assert (last["股票代码"], last["公告日期"], last["来源"]) == ("600020", "2026-10-28", "bg")


def test_failed_and_unpriced_stocks_are_not_marked_as_checked(tmp_path, monkeypatch):
    monkeypatch.setitem(MockPriceClient.PRICES, "688004", [])
    service = make_service(tmp_path)
    service.prices = BrokenPriceClient("300003", RuntimeError("bad data"))
    service.run()
    assert service.repository.checked(service.period) == set()


def test_two_runs_at_the_same_time_save_each_stock_once(tmp_path):
    """The second run finishes while the first one is still checking prices."""
    class SlowPriceClient(MockPriceClient):
        def get_daily(self, code, announce_date):
            make_service(tmp_path).run()
            return super().get_daily(code, announce_date)

    service = make_service(tmp_path)
    service.prices = SlowPriceClient()
    service.run()
    assert len(service.repository.load(service.period)) == 2


def test_command_line(tmp_path, monkeypatch, capsys):
    """Run yg, kb and bg in turn, as a user would."""
    use_mocks(monkeypatch, tmp_path)
    for source, count in [("yg", 2), ("kb", 1), ("bg", 1)]:
        monkeypatch.setattr(sys, "argv", ["main.py", "2026", "3", source])
        assert main.main() == 0
        output = capsys.readouterr().out
        assert f"New gap stocks: {count}" in output
        assert "600001" not in output  # The stocks are only in the JSON


@pytest.mark.parametrize("arguments, message", [
    ([], "Usage"),
    (["2026", "3", "xx"], "Usage"),
    (["2026", "5", "yg"], "Quarter must be"),
    (["abc", "3", "yg"], "invalid literal"),
])
def test_command_line_problems(arguments, message, tmp_path, monkeypatch, capsys):
    use_mocks(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["main.py"] + arguments)
    assert main.main() == 1
    assert message in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []
