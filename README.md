# Financial Data Analysis

A command line tool that finds Chinese A-shares whose price gaps up by at least 3% after strong earnings news. It writes one JSON file per quarter, in the format that the Financial Research App reads.

> **Status:** `yg` uses real data from AKShare and BaoStock. `kb` and `bg` are placeholders. See [Progress](docs/PROGRESS.md).

## Run

```bash
uv sync
uv run main.py 2026 3 yg
uv run pytest
```

| Argument | Values |
|---|---|
| Year | `2026` |
| Quarter | `1` to `4` |
| Source | `yg` forecasts (业绩预告), `kb` preliminary results (业绩快报), `bg` full reports (业绩报表) |

Results are saved in `data/`. `gapstock_*.json` holds the gap stocks, and `checked_*.json` remembers stocks without a gap. Running the same quarter again checks only new announcements. The tests use invented data and need no network.

## Documentation

- [Requirements](docs/REQUIREMENTS.md): what the tool must do
- [Architecture](docs/ARCHITECTURE.md): the classes and why they exist
- [Progress](docs/PROGRESS.md): what is done and the next small step
