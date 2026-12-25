import akshare as ak


class EarningsSource:
    """Share the steps that are the same for all three kinds of earnings news.

    A child class says where its rows come from and which rows are strong enough.
    """

    name = ""
    date_column = "公告日期"
    growth_column = "净利润-同比增长"
    min_growth = 40

    def fetch(self, period):
        """Return one dictionary per row for the report period."""
        raise NotImplementedError("Each child class must write its own fetch().")

    def is_candidate(self, row):
        """Check the growth rate. A missing rate (NaN) is never above the limit."""
        return row[self.growth_column] > self.min_growth

    def select(self, rows):
        """Keep strong rows, one per stock code, with the same keys for every source."""
        stocks = []
        used_codes = set()
        for row in rows:
            code = row["股票代码"]
            if code in used_codes or not self.is_candidate(row):
                continue
            used_codes.add(code)
            stocks.append({
                "股票代码": code,
                "股票简称": row["股票简称"],
                "公告日期": str(row[self.date_column]),
            })
        return stocks


class ForecastSource(EarningsSource):
    """yg — earnings forecasts (业绩预告) from ak.stock_yjyg_em."""

    name = "yg"
    growth_column = "业绩变动幅度"

    def fetch(self, period):
        """Read every forecast for the quarter. This can take a few seconds."""
        table = ak.stock_yjyg_em(date=period.date_text())
        return table.to_dict("records")

    def is_candidate(self, row):
        """Keep profit increases measured without one-off items."""
        return (
            row["预告类型"] == "预增"
            and row["预测指标"] == "扣除非经常性损益后的净利润"
            and super().is_candidate(row)
        )


class ExpressSource(EarningsSource):
    """kb — preliminary results (业绩快报) from ak.stock_yjkb_em."""

    name = "kb"

    def fetch(self, period):
        """Read every preliminary result for the quarter. There may be none yet."""
        table = ak.stock_yjkb_em(date=period.date_text())
        return table.to_dict("records")

    def is_candidate(self, row):
        """Growth alone is not enough: the company must also make a profit."""
        return row["净利润-净利润"] > 0 and super().is_candidate(row)


class ReportSource(EarningsSource):
    """bg — full reports (业绩报表) from ak.stock_yjbb_em."""

    name = "bg"
    date_column = "最新公告日期"

    def fetch(self, period):
        """Read every full report for the quarter. This can take a minute."""
        table = ak.stock_yjbb_em(date=period.date_text())
        return table.to_dict("records")

    def is_candidate(self, row):
        """Use the same rule as kb: a profit, and enough growth."""
        return row["净利润-净利润"] > 0 and super().is_candidate(row)
