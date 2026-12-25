import sys

from earnings_sources import ExpressSource, ReportSource
from gap_stock_repository import GapStockRepository
from gap_stock_service import GapStockService
from mock_data import MockForecastSource, MockPriceClient

USAGE = "Usage: uv run main.py YEAR QUARTER SOURCE, for example: uv run main.py 2026 3 yg"

# TODO Step 3: replace MockForecastSource with ForecastSource.
SOURCES = {"yg": MockForecastSource, "kb": ExpressSource, "bg": ReportSource}

# TODO Step 4: replace MockPriceClient with BaoStockClient and the folder with "data".
PRICE_CLIENT = MockPriceClient
OUTPUT_FOLDER = "mock_output"


def main():
    """Read the command line, connect the objects and print the result."""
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
    except (ValueError, NotImplementedError) as error:
        print(error)
        return 1

    if OUTPUT_FOLDER == "mock_output":
        print("MOCK DATA: these companies are invented.")
    print(f"Candidates: {result['candidates']}")
    print(f"New gap stocks: {len(result['new'])}")
    for stock in result["new"]:
        print(f"  {stock['股票代码']} {stock['股票简称']} {stock['跳空涨幅']:+.1%}")
    print(f"Waiting for prices: {len(result['waiting'])}")
    print(f"File: {repository.path(service.period)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
