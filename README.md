# SEC 13F Holdings Tracker

A Python + SQL tool that pulls quarterly **13F-HR filings** from the U.S.
Securities and Exchange Commission (SEC) and analyzes what major institutional
investors — hedge funds, asset managers — hold in their portfolios.

Every investment manager with over $100M under management must disclose its U.S.
equity holdings each quarter in a 13F filing. This project ingests those filings
directly from the SEC's public EDGAR system, stores them in a SQLite database,
and runs SQL queries to answer questions like:

- Which stocks are held by the most funds? ("follow the smart money")
- What are the largest individual positions across all tracked funds?
- Which funds run the most concentrated portfolios?

## Example output

```
=== MOST WIDELY-HELD STOCKS (by number of funds) ===
Issuer        Funds  Total Value
--------------------------------
APPLE INC     2      $55,000,000
COCA COLA CO  1      $25,000,000

=== PORTFOLIO CONCENTRATION (top holding as % of portfolio) ===
Fund                Top Holding  % of Portfolio
-----------------------------------------------
Berkshire Hathaway  APPLE INC    66.7
```

## How it works

```
SEC EDGAR  ->  sec_client.py  ->  database.py (SQLite)  ->  analysis.py
 (13F XML)      fetch + parse       load into tables        SQL queries
```

| File           | Responsibility                                             |
|----------------|------------------------------------------------------------|
| `config.py`    | Which funds to track (by SEC CIK) and your SEC contact info |
| `sec_client.py`| Fetches filings from EDGAR and parses the holdings XML      |
| `database.py`  | Creates the SQLite schema and loads holdings                |
| `analysis.py`  | SQL queries: most-held stocks, largest positions, concentration |
| `main.py`      | Ties the pipeline together                                  |

## Setup

No third-party packages are required — the project uses only the Python
standard library (`urllib`, `xml`, `sqlite3`). Python 3.9+ recommended.

1. Open `config.py` and set `USER_AGENT` to your name and email. **The SEC
   requires this** on every request and will block requests without it:
   ```python
   USER_AGENT = "Jane Doe jane@university.edu"
   ```
2. (Optional) Edit the `FUNDS` dictionary to track different investors. Look up
   a fund's CIK on [EDGAR](https://www.sec.gov/cgi-bin/browse-edgar).

## Usage

```bash
python main.py            # fetch latest filings from SEC EDGAR, then analyze
python main.py --analyze  # skip fetching; re-run analysis on the saved database
```

The first run downloads filings and writes `holdings.db`. You can then browse
that file with a SQLite viewer, or re-run `--analyze` to query it without
hitting the SEC again.

## Notes & limitations

- **Value units:** 13F `value` was reported in *thousands* of dollars before
  2023 and in *whole* dollars from 2023 onward. The parser normalizes both to
  whole dollars.
- **Stocks are identified by CUSIP**, not ticker. This project uses the issuer
  name from the filing; mapping CUSIP → ticker would require a separate
  (partly licensed) dataset.
- 13F filings cover **long U.S. equity positions only** — they exclude shorts,
  cash, bonds, and non-U.S. holdings, so they are a partial view of a fund.
- Data is for educational use. Filings can lag the market by up to 45 days.

## Possible extensions

- Track multiple quarters and report position **changes** (what a fund bought
  or sold quarter-over-quarter)
- Add CUSIP → ticker mapping for recognizable symbols
- Chart the most-held stocks with matplotlib
- Add a command-line argument to query a single fund
