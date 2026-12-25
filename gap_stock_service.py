from gap_rules import detect_gap, find_announcement_index
from report_period import ReportPeriod


class GapStockService:
    """Run the whole flow without knowing where the data comes from."""

    def __init__(self, year, quarter, source, prices, repository):
        """Create the period here. The other three objects are passed in."""
        self.period = ReportPeriod(year, quarter)  # composition
        self.source = source                       # aggregation, by dependency injection
        self.prices = prices
        self.repository = repository

    def run(self):
        """Find new gap stocks, save them and return a short summary."""
        candidates = self.source.select(self.source.fetch(self.period))
        found = self.repository.found_codes(self.period)
        new = []
        waiting = []

        for stock in candidates:
            if stock["股票代码"] in found:
                continue
            bars = self.prices.get_daily(stock["股票代码"], stock["公告日期"])
            index = find_announcement_index(bars, stock["公告日期"])
            gap = None
            if index is not None:
                gap = detect_gap(bars, index)

            if gap is not None:
                new.append({**stock, "跳空涨幅": gap, "来源": self.source.name})
            elif index == len(bars) - 1:
                # The next trading day has no price yet. The next run checks it again.
                waiting.append(stock)

        self.repository.add(self.period, new)
        return {"candidates": len(candidates), "new": new, "waiting": waiting}
