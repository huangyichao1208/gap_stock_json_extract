import json
from pathlib import Path


class GapStockRepository:
    """Read and write two JSON files per report period.

    gapstock_20260930.json holds the gap stocks, for people and the web app.
    checked_20260930.json holds stocks without a gap, so they are not checked twice.
    """

    def __init__(self, folder):
        self.folder = Path(folder)

    def path(self, period):
        """Use the file name that the web app already reads."""
        return self.folder / f"gapstock_{period.date_text()}.json"

    def checked_path(self, period):
        return self.folder / f"checked_{period.date_text()}.json"

    def read(self, path):
        """Return the saved stocks, or an empty list before the first run."""
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def write(self, path, stocks):
        """Replace the whole file."""
        self.folder.mkdir(parents=True, exist_ok=True)
        text = json.dumps(stocks, indent=4, ensure_ascii=False)
        path.write_text(text, encoding="utf-8")

    def load(self, period):
        """Return the gap stocks already saved."""
        return self.read(self.path(period))

    def found_codes(self, period):
        """Return the codes already found this period, from any source."""
        return {stock["股票代码"] for stock in self.load(period)}

    def checked(self, period):
        """Return pairs such as ("600001", "2026-10-14"), from any source.

        One code can have several dates, because yg and kb are separate announcements.
        """
        stocks = self.read(self.checked_path(period))
        return {(stock["股票代码"], stock["公告日期"]) for stock in stocks}

    def add(self, period, stocks):
        """Append new stocks. Leave the file alone when there is nothing new."""
        # Check again here, because another run may have saved the same stocks.
        found = self.found_codes(period)
        new = [stock for stock in stocks if stock["股票代码"] not in found]
        if not new:
            return
        self.write(self.path(period), self.load(period) + new)

    def add_checked(self, period, stocks):
        """Append stocks without a gap, with the same rule as add()."""
        done = self.checked(period)
        new = [s for s in stocks if (s["股票代码"], s["公告日期"]) not in done]
        if not new:
            return
        path = self.checked_path(period)
        self.write(path, self.read(path) + new)
