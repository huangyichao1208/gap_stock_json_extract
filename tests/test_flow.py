import json
import sys

import pytest

import main
from gap_stock_repository import GapStockRepository
from gap_stock_service import GapStockService
from mock_data import MockForecastSource, MockPriceClient, bars


def make_service(folder):
    """Inject mock objects and a temporary folder."""
    return GapStockService(
        2026, 3, MockForecastSource(), MockPriceClient(), GapStockRepository(folder)
    )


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


def test_command_line(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "OUTPUT_FOLDER", tmp_path)
    monkeypatch.setattr(sys, "argv", ["main.py", "2026", "3", "yg"])
    assert main.main() == 0
    assert "New gap stocks: 2" in capsys.readouterr().out


@pytest.mark.parametrize("arguments, message", [
    ([], "Usage"),
    (["2026", "3", "xx"], "Usage"),
    (["2026", "5", "yg"], "Quarter must be"),
    (["abc", "3", "yg"], "invalid literal"),
    (["2026", "3", "kb"], "The kb source is not built yet."),
    (["2026", "3", "bg"], "The bg source is not built yet."),
])
def test_command_line_problems(arguments, message, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "OUTPUT_FOLDER", tmp_path)
    monkeypatch.setattr(sys, "argv", ["main.py"] + arguments)
    assert main.main() == 1
    assert message in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []
