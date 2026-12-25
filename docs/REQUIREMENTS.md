# Requirements

## Rules

| Rule | Detail |
|---|---|
| Input | Year, quarter and source, read from `sys.argv` |
| `yg` candidates | 预告类型 is 预增, 预测指标 is 扣除非经常性损益后的净利润 and growth is above 40% |
| `kb` and `bg` candidates | Net profit is above 0 and growth is above 40% |
| Gap | A day's low is at least 3% above the previous trading day's high |
| Days checked | The trading day after the announcement first, then the announcement day. Either gap is enough |
| Weekend announcement | Use the Friday before it. Check Monday against Friday, then Friday against Thursday. Either gap is enough |
| No price for the next trading day yet | Count the stock as waiting. Compare it again on the next run |
| No price up to the announcement day | Skip the stock. It is usually newly listed |
| Output | One `gapstock_YYYYMMDD.json` per quarter, with a 来源 (source) field |
| Duplicates | Skip a stock code already found in the same quarter, from any source |
| Checked stocks | Save stocks without a gap in `checked_YYYYMMDD.json`, and do not ask for their prices again. All sources share this file, matched by stock code and announcement date |
| Saving | Write old plus new, and only when there is something new. Git keeps earlier versions |

## Not decided yet

- **Stock codes.** The old scripts skip codes starting with 003 and 302. Should they be included?

# FR01
Build end-to-end yg flow with mock data.
Real APIs (AKShare, BaoStock) and edge cases will be added later.

# FR02
Use real data for yg: forecasts from AKShare and daily prices from BaoStock.
- Log in to BaoStock once. Query 10 days on each side of the announcement.
- One failed stock does not stop the run. Show its code and reason at the end. The next run checks it again.
- If the connection is lost, log in once more. If that fails, keep the stocks already found and stop with a message.
- A stock with no prices, such as a new listing, gives `[]` and is skipped.
- Show a percentage when there are at least 50 stocks.
- The mock data is now used only by the tests.

# FR03
Ask for prices only for stocks that have not been checked before.
- To check = candidates - gap stocks - checked stocks.
- A stock is checked when the next trading day's price exists and there is no gap.
- Waiting stocks, failed stocks and stocks without prices are not marked as checked, so the next run tries them again.
- A new announcement date means a new check. The new date replaced the old one until FR04.
- Log in to BaoStock only when there is a price to ask for. The percentage counts only the stocks to check.

# FR04
Build `kb` with preliminary results from AKShare.
- Keep a company when net profit is above 0 and growth is above 40%.
- A stock that already has a gap from `yg` is not checked again and keeps its source.
- `yg` and `kb` share `checked_YYYYMMDD.json`. One code can have several announcement dates, and old entries are never replaced.

# FR05
Build `bg` with full reports from AKShare.
- Use the same rule as `kb`: net profit above 0 and growth above 40%.
- The announcement date is 最新公告日期, the date of the latest announcement. It can be later than the first report.
- A stock that already has a gap from `yg` or `kb` is not checked again and keeps its source.
- `bg` shares `checked_YYYYMMDD.json` with the other two sources.
