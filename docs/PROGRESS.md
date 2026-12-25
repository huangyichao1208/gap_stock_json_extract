# Progress

**Now:** FR02 (Steps 3 and 4) is done.
**Next:** Step 2.

Each step is one small commit. Search the code for `TODO Step` to find where to work.

| Step | Work | Where | Done when |
|---|---|---|---|
| ✅ 1 | Skeleton, with `yg` running on mock data | All files | `uv run main.py 2026 3 yg` finds 2 mock stocks |
| 2 | Keep one `.bak` before replacing the JSON | `GapStockRepository.add()` | A test shows that `.bak` holds the previous version |
| ✅ 3 | Get real forecasts with `ak.stock_yjyg_em` | `ForecastSource.fetch()`, `main.py` | Real candidates are counted |
| ✅ 4 | Get real prices from BaoStock | `BaoStockClient.get_daily()`, `main.py` | A real quarter is saved in `data/` |
| 5 | Decide whether to include codes starting with 003 and 302 | `REQUIREMENTS.md`, then `add_exchange()` | The decision has a test |
| 6 | Build `kb` | `ExpressSource` | `uv run main.py 2026 3 kb` works |
| 7 | Build `bg` | `ReportSource` | `uv run main.py 2026 3 bg` works |
| 8 | Show the results in the web app | Financial Research App | The Gap Stocks page shows the new quarter |

## Log

- 2026-12-25: First real run for 2026 Q3: 109 candidates, 9 gap stocks, 0 failed. `add()` now checks for duplicates again before writing.
- 2026-12-25: FR02. `yg` uses AKShare and BaoStock. One failed stock no longer stops the run, and long runs show a percentage. Decided that a weekend announcement counts either gap.
- 2026-12-24: Stocks without a price up to the announcement day are skipped, not counted as waiting.
- 2026-12-23: Step 1. Added the classes, the command line, mock data, tests and these documents.
