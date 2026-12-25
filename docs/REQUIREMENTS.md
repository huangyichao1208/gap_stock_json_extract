# Requirements

## Rules

| Rule | Detail |
|---|---|
| Input | Year, quarter and source, read from `sys.argv` |
| `yg` candidates | 预告类型 is 预增, 预测指标 is 扣除非经常性损益后的净利润 and growth is above 40% |
| `kb` and `bg` candidates | Net profit is above 0 and growth is above 40% |
| Gap | A day's low is at least 3% above the previous trading day's high |
| Days checked | The trading day after the announcement first, then the announcement day |
| No price for the next trading day yet | Count the stock as waiting. Compare it again on the next run |
| No price up to the announcement day | Skip the stock. It is usually newly listed |
| Output | One `gapstock_YYYYMMDD.json` per quarter, with a 来源 (source) field |
| Duplicates | Skip a stock code already found in the same quarter, from any source |
| Saving | Write only when there are new stocks. Keep one `.bak` of the previous version |

## Not decided yet

- **Weekend announcements.** The rule falls back to Friday and can count a gap that happened before the news. Should it check only the next trading day?
- **Stock codes.** The old scripts skip codes starting with 003 and 302. Should they be included?

# FR01
Build end-to-end yg flow with mock data.
Real APIs (AKShare, BaoStock) and edge cases will be added later.