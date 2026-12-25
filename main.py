import sys

from earnings_sources import ExpressSource, ForecastSource, ReportSource
from gap_stock_repository import GapStockRepository
from gap_stock_service import GapStockService
from price_client import BaoStockClient

USAGE = "Usage: uv run main.py YEAR QUARTER SOURCE, for example: uv run main.py 2026 3 yg"

SOURCES = {"yg": ForecastSource, "kb": ExpressSource, "bg": ReportSource}

PRICE_CLIENT = BaoStockClient
OUTPUT_FOLDER = "data"


def main():
    """Read the command line, connect the objects and print a summary."""
    if len(sys.argv) != 4 or sys.argv[3] not in SOURCES:
        print(USAGE)
        print("SOURCE is one of: " + ", ".join(SOURCES))
        return 1

    try:
        year = int(sys.argv[1])
        quarter = int(sys.argv[2])
        source = SOURCES[sys.argv[3]]()
        repository = GapStockRepository(OUTPUT_FOLDER)
        service = GapStockService(year, quarter, source, PRICE_CLIENT(), repository)
        result = service.run()
    except (ValueError, NotImplementedError, OSError) as error:
        # OSError includes network problems from both AKShare and BaoStock.
        print(f"Stopped: {error}")
        return 1

    print(f"Candidates: {result['candidates']}")
    print(f"Not checked before: {result['to_check']}")
    print(f"New gap stocks: {len(result['new'])}")
    print(f"Waiting for prices: {len(result['waiting'])}")
    print(f"Failed: {len(result['failed'])}")
    for stock in result["failed"]:
        print(f"  {stock['股票代码']} {stock['股票简称']} {stock['原因']}")
    print(f"File: {repository.path(service.period)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
