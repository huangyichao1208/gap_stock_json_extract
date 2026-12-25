# Architecture

## Flow

```text
main.py  →  GapStockService.run()
              ├── source.fetch() and source.select()   strong earnings news
              ├── repository.found_codes(), checked()   skip stocks already checked
              ├── prices.get_daily()                   daily prices
              ├── detect_gap()                         at least 3%
              └── repository.add(), add_checked()      two JSON files per quarter
```

## Files

| File | Contains | Responsibility |
|---|---|---|
| `main.py` | `main()` | Read `sys.argv`, create the objects and print the result |
| `gap_stock_service.py` | `GapStockService` | Run the steps in order |
| `earnings_sources.py` | `EarningsSource` and three children | Get earnings news and select strong companies |
| `price_client.py` | `BaoStockClient`, `add_exchange()` | Log in once and get daily prices |
| `gap_stock_repository.py` | `GapStockRepository` | Read and write the JSON files |
| `report_period.py` | `ReportPeriod` | Turn 2026 and 3 into `20260930` |
| `gap_rules.py` | Two functions | Calculate the gap |
| `mock_data.py` | `MockForecastSource`, `MockExpressSource`, `MockPriceClient` | Invented data for the tests |

## Object-oriented ideas

| Idea | Where | Why |
|---|---|---|
| Inheritance | `ForecastSource` and `ExpressSource` are `EarningsSource` classes | Replaces three copied folders with one shared parent |
| Polymorphism | `source.fetch()`, `source.is_candidate()` | The service treats every source the same way |
| Composition | The service creates its own `ReportPeriod` | The period belongs only to that service |
| Aggregation | The service holds a source, a price client and a repository | They are created outside and can exist without it |
| Dependency injection | Those three are passed to `__init__()` | Mock objects can replace the network |

## Decisions

- **Functions for the gap rules.** They only turn input into output and hold no data, so a class would add nothing.
- **Files named by quarter, not run date.** Quarters cannot mix, and there are no old dated files to find and delete.
- **Checked stocks have their own file.** The web app reads `gapstock_*.json`, so stocks without a gap must not be in it.
- **All sources share the checked file.** A stock is matched by code and announcement date. The same code with a new date, such as a `kb` after a `yg`, is a new check.
- **No list of waiting stocks.** A stock without a price is not saved, so the next run checks it again.
- **One failed stock is skipped, a lost connection stops the run.** The first affects one company. The second would make every later company look as if it had no price.
- **Stocks are saved in `finally`.** Stocks already found are kept after an error or Ctrl+C.
- **Mock data is only for tests.** The tests pass mock objects in and write to a temporary folder, so invented companies never reach `data/`.
