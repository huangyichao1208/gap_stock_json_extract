from gap_rules import detect_gap, find_announcement_index
from report_period import ReportPeriod


def show_progress(number, total):
    """Show a percentage on one line when there are at least 50 stocks."""
    if total >= 50:
        end = "\n" if number == total else ""
        print(f"\rChecking prices: {number / total:.0%}", end=end, flush=True)


class GapStockService:
    """Run the whole flow without knowing where the data comes from."""

    def __init__(self, year, quarter, source, prices, repository):
        """Create the period here. The other three objects are passed in."""
        self.period = ReportPeriod(year, quarter)  # composition
        self.source = source                       # aggregation, by dependency injection
        self.prices = prices
        self.repository = repository

    def not_checked_yet(self, candidates):
        """Leave out gap stocks and stocks checked for the same announcement."""
        found = self.repository.found_codes(self.period)
        dates = self.repository.checked_dates(self.period)
        return [
            stock for stock in candidates
            if stock["股票代码"] not in found
            and dates.get(stock["股票代码"]) != stock["公告日期"]
        ]

    def run(self):
        """Find new gap stocks, save them and return a short summary."""
        candidates = self.source.select(self.source.fetch(self.period))
        to_check = self.not_checked_yet(candidates)
        new = []
        checked = []
        waiting = []
        failed = []

        try:
            for number, stock in enumerate(to_check, start=1):
                show_progress(number, len(to_check))
                try:
                    bars = self.prices.get_daily(stock["股票代码"], stock["公告日期"])
                    index = find_announcement_index(bars, stock["公告日期"])
                    gap = None
                    if index is not None:
                        gap = detect_gap(bars, index)
                except ConnectionError:
                    raise  # No connection means no prices for any stock, so stop.
                except Exception as error:
                    # One bad stock must not stop the others. The next run checks it again.
                    failed.append({**stock, "原因": str(error)})
                    continue

                if gap is not None:
                    new.append({**stock, "跳空涨幅": gap, "来源": self.source.name})
                elif index == len(bars) - 1:
                    # The next trading day has no price yet. The next run checks it again.
                    waiting.append(stock)
                elif index is not None:
                    # The next day's price exists and there is no gap, so this is final.
                    checked.append(stock)
        finally:
            # Runs even after an error or Ctrl+C, so finished work is kept.
            self.repository.add(self.period, new)
            self.repository.add_checked(self.period, checked)

        return {
            "candidates": len(candidates),
            "to_check": len(to_check),
            "new": new,
            "waiting": waiting,
            "failed": failed,
        }
