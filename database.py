"""SQLite storage for 13F holdings: schema creation and loading."""

import sqlite3


def connect(db_path):
    return sqlite3.connect(db_path)


def create_schema(conn):
    """Create the tables (dropping any existing ones for a clean rebuild)."""
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS holdings")
    cur.execute("DROP TABLE IF EXISTS funds")

    cur.execute("""
        CREATE TABLE funds (
            cik  TEXT PRIMARY KEY,
            name TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE holdings (
            cik          TEXT,
            fund_name    TEXT,
            filing_date  TEXT,
            issuer       TEXT,
            cusip        TEXT,
            value_usd    INTEGER,
            shares       INTEGER,
            FOREIGN KEY (cik) REFERENCES funds(cik)
        )
    """)
    conn.commit()


def insert_fund(conn, cik, name):
    conn.execute("INSERT OR REPLACE INTO funds VALUES (?, ?)", (cik, name))
    conn.commit()


def insert_holdings(conn, cik, fund_name, filing_date, holdings):
    """Bulk-insert one filing's holdings."""
    rows = [
        (cik, fund_name, filing_date,
         h["issuer"], h["cusip"], h["value"], h["shares"])
        for h in holdings
    ]
    conn.executemany(
        "INSERT INTO holdings "
        "(cik, fund_name, filing_date, issuer, cusip, value_usd, shares) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    return len(rows)
