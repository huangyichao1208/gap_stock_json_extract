import json
from pathlib import Path


class GapStockRepository:
    """Read and write one JSON file per report period."""

    def __init__(self, folder):
        self.folder = Path(folder)

    def path(self, period):
        """Use the file name that the web app already reads."""
        return self.folder / f"gapstock_{period.date_text()}.json"

    def load(self, period):
        """Return the saved stocks, or an empty list before the first run."""
        path = self.path(period)
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def found_codes(self, period):
        """Return the codes already found this period, from any source."""
        return {stock["股票代码"] for stock in self.load(period)}

    def add(self, period, stocks):
        """Append new stocks. Leave the file alone when there is nothing new."""
        # Check again here, because another run may have saved the same stocks.
        found = self.found_codes(period)
        new = [stock for stock in stocks if stock["股票代码"] not in found]
        if not new:
            return
        merged = self.load(period) + new
        path = self.path(period)
        self.folder.mkdir(parents=True, exist_ok=True)
        # TODO Step 2: copy the current file to .bak before replacing it.
        text = json.dumps(merged, indent=4, ensure_ascii=False)
        path.write_text(text, encoding="utf-8")
