import socket
from datetime import date, timedelta

import baostock as bs


def add_exchange(code):
    """Turn 600000 into sh.600000. Return None for a code that is not supported."""
    if code.startswith(("600", "601", "603", "605", "688")):
        return "sh." + code
    if code.startswith(("000", "001", "002", "300", "301")):
        return "sz." + code
    return None


class BaoStockClient:
    """Read daily prices from BaoStock."""

    DAYS = 10
    TIMEOUT = 30

    def __init__(self):
        """Do not log in yet, because there may be nothing to check."""
        self.logged_in = False

    def login(self):
        """Open a new connection, or raise ConnectionError."""
        # BaoStock has no time limit of its own, so it could wait forever.
        socket.setdefaulttimeout(self.TIMEOUT)
        result = bs.login()
        socket.setdefaulttimeout(None)
        if result.error_code != "0":
            raise ConnectionError(f"BaoStock login failed: {result.error_msg}")
        self.logged_in = True

    def query(self, code, start, end):
        """Ask BaoStock for unadjusted daily prices."""
        return bs.query_history_k_data_plus(
            code, "date,low,high", start_date=start, end_date=end,
            frequency="d", adjustflag="3",
        )

    def get_daily(self, code, announce_date):
        """Return daily prices around the announcement, oldest first.

        Each day is a dictionary with "date", "low" and "high", for example
        {"date": "2026-10-14", "low": "10.5000", "high": "11.0000"}.
        The list is empty when there are no prices, as for a new stock.
        """
        full_code = add_exchange(code)
        if full_code is None:
            return []

        # Log in for the first stock, then use the same connection for the others.
        if not self.logged_in:
            self.login()

        day = date.fromisoformat(announce_date)
        start = str(day - timedelta(days=self.DAYS))
        end = str(day + timedelta(days=self.DAYS))

        result = self.query(full_code, start, end)
        if self.is_connection_error(result):
            # Log in again, so a late answer cannot be mistaken for the next stock.
            self.login()
            result = self.query(full_code, start, end)
            if self.is_connection_error(result):
                raise ConnectionError(f"BaoStock connection lost: {result.error_msg}")
        if result.error_code != "0":
            raise RuntimeError(f"BaoStock error {result.error_code}: {result.error_msg}")

        bars = []
        while result.next():
            bars.append(dict(zip(result.fields, result.get_row_data())))
        return bars

    def is_connection_error(self, result):
        """Codes 10001... are login problems and 10002... are network problems."""
        return result.error_code.startswith(("10001", "10002"))
