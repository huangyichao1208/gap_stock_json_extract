# Progress

**Now:** Step 1 is done.
**Next:** Step 2.

Each step is one small commit. Search the code for `TODO Step` to find where to work.

| Step | Work | Where | Done when |
|---|---|---|---|
| ✅ 1 | Skeleton, with `yg` running on mock data | All files | `uv run main.py 2026 3 yg` finds 2 mock stocks |
| 2 | Keep one `.bak` before replacing the JSON | `GapStockRepository.add()` | A test shows that `.bak` holds the previous version |
| 3 | Get real forecasts with `ak.stock_yjyg_em` | `ForecastSource.fetch()`, `main.py` | Real candidates are counted. No gaps yet, because prices are still mock |
| 4 | Get real prices from BaoStock | `BaoStockClient.get_daily()`, `main.py` | A real quarter is saved in `data/` |
| 5 | Decide the open rules for weekends and stock codes | `REQUIREMENTS.md`, then the code | Each decision has a test |
| 6 | Build `kb` | `ExpressSource` | `uv run main.py 2026 3 kb` works |
| 7 | Build `bg` | `ReportSource` | `uv run main.py 2026 3 bg` works |
| 8 | Show the results in the web app | Financial Research App | The Gap Stocks page shows the new quarter |

**Idea for Step 4, not decided:** One stock that fails, such as a new stock that is not listed yet, should not stop the whole run. First test what BaoStock returns for such a stock.

## Log

- 2026-12-24: Stocks without a price up to the announcement day are skipped, not counted as waiting.
- 2026-12-23: Step 1. Added the classes, the command line, mock data, tests and these documents.
