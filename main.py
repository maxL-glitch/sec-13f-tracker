"""
SEC 13F Holdings Tracker — entry point.

Pipeline:
  1. For each configured fund, fetch its latest 13F-HR filing from SEC EDGAR
  2. Parse the holdings and load them into a SQLite database
  3. Run analysis queries over the combined data

Usage:
    python main.py            # fetch from SEC EDGAR, then analyze
    python main.py --analyze  # skip fetching, just re-run analysis on holdings.db
"""

import sys

import config
import database
import analysis


def build_database():
    import sec_client  # imported here so --analyze works without a network call

    if "CHANGE ME" in config.USER_AGENT:
        sys.exit(
            "Set USER_AGENT in config.py to your name and email first "
            "(the SEC requires it)."
        )

    conn = database.connect(config.DB_PATH)
    database.create_schema(conn)

    for cik, name in config.FUNDS.items():
        print(f"Fetching {name} (CIK {cik}) ...")
        try:
            filings = sec_client.fetch_fund_holdings(cik, config.FILINGS_PER_FUND)
        except Exception as e:
            print(f"  skipped: {e}")
            continue

        if not filings:
            print("  no 13F filings found")
            continue

        database.insert_fund(conn, cik, name)
        for filing_date, holdings in filings:
            n = database.insert_holdings(conn, cik, name, filing_date, holdings)
            print(f"  {filing_date}: loaded {n} holdings")

    return conn


def main():
    if "--analyze" in sys.argv:
        conn = database.connect(config.DB_PATH)
    else:
        conn = build_database()

    analysis.run_all(conn)
    conn.close()


if __name__ == "__main__":
    main()
