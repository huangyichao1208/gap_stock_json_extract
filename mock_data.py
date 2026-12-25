"""Invented companies and prices, so the tests run without the network."""

from datetime import date

from earnings_sources import ExpressSource, ForecastSource, ReportSource

PROFIT = "扣除非经常性损益后的净利润"


def forecast(code, name, growth, kind="预增", indicator=PROFIT):
    """Build one row with the columns that ForecastSource uses."""
    return {
        "股票代码": code,
        "股票简称": name,
        "预测指标": indicator,
        "预告类型": kind,
        "业绩变动幅度": growth,
        "公告日期": date(2026, 10, 14),  # AKShare returns date objects
    }


def express(code, name, growth, profit=1000000.0):
    """Build one row with the columns that ExpressSource uses."""
    return {
        "股票代码": code,
        "股票简称": name,
        "净利润-净利润": profit,
        "净利润-同比增长": growth,
        "公告日期": date(2026, 10, 21),
    }


def report(code, name, growth, profit=1000000.0):
    """Build one row with the columns that ReportSource uses."""
    return {
        "股票代码": code,
        "股票简称": name,
        "净利润-净利润": profit,
        "净利润-同比增长": growth,
        "最新公告日期": date(2026, 10, 28),
    }


def bars(*days):
    """Build daily prices from (date, low, high). BaoStock also returns text."""
    return [{"date": day, "low": low, "high": high} for day, low, high in days]


class MockForecastSource(ForecastSource):
    """Replace only fetch(). The real yg rules still choose the stocks."""

    ROWS = [
        forecast("600001", "示例次日跳空", 120.5),
        forecast("000002", "示例当日跳空", 88.0),
        forecast("300003", "示例跳空太小", 65.0),
        forecast("688004", "示例等待行情", 300.0),
        forecast("600005", "示例增长不足", 35.0),
        forecast("600006", "示例扭亏", 500.0, kind="扭亏"),
        forecast("600007", "示例营业收入", 90.0, indicator="营业收入"),
        forecast("600008", "示例没有幅度", float("nan")),
    ]

    def fetch(self, period):
        """Return the same rows for every period."""
        return self.ROWS


class MockExpressSource(ExpressSource):
    """Replace only fetch(). The real kb rules still choose the stocks."""

    ROWS = [
        express("600001", "示例次日跳空", 110.0),  # yg already found this one
        express("300003", "示例跳空太小", 60.0),   # yg checked it for an earlier date
        express("600010", "示例快报跳空", 75.0),
        express("600011", "示例亏损", 80.0, profit=-1000000.0),
        express("600012", "示例增长不足", 40.0),
    ]

    def fetch(self, period):
        """Return the same rows for every period."""
        return self.ROWS


class MockReportSource(ReportSource):
    """Replace only fetch(). The real bg rules still choose the stocks."""

    ROWS = [
        report("600001", "示例次日跳空", 115.0),  # yg already found this one
        report("600010", "示例快报跳空", 76.0),   # kb already found this one
        report("600020", "示例报表跳空", 55.0),
        report("600021", "示例亏损", 80.0, profit=-1000000.0),
        report("600022", "示例增长不足", 40.0),
    ]

    def fetch(self, period):
        """Return the same rows for every period."""
        return self.ROWS


class MockPriceClient:
    """Offer the same method as BaoStockClient without using the network."""

    PRICES = {
        # Gap on the day after the announcement: 10.50 / 10.00 = +5%
        "600001": bars(
            ("2026-10-13", "9.60", "9.90"),
            ("2026-10-14", "9.70", "10.00"),
            ("2026-10-15", "10.50", "11.00"),
        ),
        # Gap on the announcement day: 20.80 / 20.00 = +4%
        "000002": bars(
            ("2026-10-13", "19.50", "20.00"),
            ("2026-10-14", "20.80", "21.50"),
            ("2026-10-15", "20.90", "21.80"),
        ),
        # Only +2%, below the 3% rule. No gap after the kb announcement either
        "300003": bars(
            ("2026-10-13", "29.00", "30.00"),
            ("2026-10-14", "29.50", "30.00"),
            ("2026-10-15", "30.60", "31.00"),
            ("2026-10-21", "30.50", "31.00"),
            ("2026-10-22", "30.80", "31.50"),
        ),
        # Gap after the kb announcement: 5.30 / 5.00 = +6%
        "600010": bars(
            ("2026-10-20", "4.80", "4.90"),
            ("2026-10-21", "4.85", "5.00"),
            ("2026-10-22", "5.30", "5.50"),
        ),
        # Gap after the bg announcement: 8.40 / 8.00 = +5%
        "600020": bars(
            ("2026-10-27", "7.70", "7.90"),
            ("2026-10-28", "7.80", "8.00"),
            ("2026-10-29", "8.40", "8.60"),
        ),
        # No price after the announcement day yet
        "688004": bars(
            ("2026-10-13", "49.00", "50.00"),
            ("2026-10-14", "49.50", "50.50"),
        ),
    }

    def get_daily(self, code, announce_date):
        """Return an empty list for an unknown code."""
        return self.PRICES.get(code, [])
