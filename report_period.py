class ReportPeriod:
    """Turn a year and quarter into the quarter-end date used everywhere else."""

    QUARTER_ENDS = {1: "0331", 2: "0630", 3: "0930", 4: "1231"}

    def __init__(self, year, quarter):
        """Reject a quarter outside 1 to 4."""
        if quarter not in self.QUARTER_ENDS:
            raise ValueError("Quarter must be 1, 2, 3 or 4.")
        self.year = year
        self.quarter = quarter

    def date_text(self):
        """Return the quarter end in AKShare's format, such as 20260930."""
        return f"{self.year}{self.QUARTER_ENDS[self.quarter]}"
