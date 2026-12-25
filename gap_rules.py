"""Plain functions: the same input always gives the same output, so no class is needed."""

MIN_GAP = 0.03


def find_announcement_index(bars, announce_date):
    """Find the announcement day, or the last trading day before it."""
    result = None
    for index, bar in enumerate(bars):
        if bar["date"] <= announce_date:
            result = index
    return result


def detect_gap(bars, index):
    """Return the upward gap as a decimal, or None if it is below 3%.

    Check the day after the announcement first. Then check the announcement day
    itself, because some companies announce before the market opens.
    """
    for day in (index + 1, index):
        if day < 1 or day >= len(bars):
            continue
        low = float(bars[day]["low"])
        previous_high = float(bars[day - 1]["high"])
        # Rounding stops 0.0299999999 from failing when the gap is exactly 3%.
        gap = round(low / previous_high - 1, 6)
        if gap >= MIN_GAP:
            return round(gap, 3)
    return None
