class BaoStockClient:
    """Read daily prices from BaoStock."""

    def get_daily(self, code, announce_date):
        """Return daily prices around the announcement, oldest first.

        Each day is a dictionary with "date", "low" and "high", for example
        {"date": "2026-10-14", "low": "10.50", "high": "11.00"}.
        """
        # TODO Step 4: log in, add the sh. or sz. prefix and query 10 days each side.
        raise NotImplementedError("BaoStock prices are not built yet.")
