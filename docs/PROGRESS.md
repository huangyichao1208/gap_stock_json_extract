# Progress

**Now:** FR05 is done. All three sources are built.
**Next:** Step 5 or 8.

Each step is one small commit.

| Step | Work | Where | Done when |
|---|---|---|---|
| ✅ 1 | Skeleton, with `yg` running on mock data | All files | `uv run main.py 2026 3 yg` finds 2 mock stocks |
| ✅ 2 | Skip stocks that were already checked (FR03) | `GapStockRepository`, `GapStockService` | A second run asks for almost no prices |
| ✅ 3 | Get real forecasts with `ak.stock_yjyg_em` | `ForecastSource.fetch()`, `main.py` | Real candidates are counted |
| ✅ 4 | Get real prices from BaoStock | `BaoStockClient.get_daily()`, `main.py` | A real quarter is saved in `data/` |
| 5 | Decide whether to include codes starting with 003 and 302 | `REQUIREMENTS.md`, then `add_exchange()` | The decision has a test |
| ✅ 6 | Build `kb` (FR04) | `ExpressSource` | `uv run main.py 2026 3 kb` works |
| ✅ 7 | Build `bg` (FR05) | `ReportSource` | `uv run main.py 2026 3 bg` works |
| 8 | Show the results in the web app | Financial Research App | The Gap Stocks page shows the new quarter |

## Log

- 2026-12-25: FR05. `bg` uses AKShare, with the same rule and the same checked file as `kb`.
- 2026-12-25: FR04. `kb` uses AKShare. `yg` and `kb` share the checked file, which now keeps every announcement date.
- 2026-12-25: FR03. Stocks without a gap are saved in `checked_YYYYMMDD.json`. Dropped the `.bak` idea, because Git keeps earlier versions.
- 2026-12-25: First real run for 2026 Q3: 109 candidates, 9 gap stocks, 0 failed. `add()` now checks for duplicates again before writing.
- 2026-12-25: FR02. `yg` uses AKShare and BaoStock. One failed stock no longer stops the run, and long runs show a percentage. Decided that a weekend announcement counts either gap.
- 2026-12-24: Stocks without a price up to the announcement day are skipped, not counted as waiting.
- 2026-12-23: Step 1. Added the classes, the command line, mock data, tests and these documents.
