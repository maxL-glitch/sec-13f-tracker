"""Analysis queries over the 13F holdings database.

This is where the SQL does the work: joining, grouping, and ranking holdings
to answer questions about what institutional investors own.
"""


def _print_rows(rows, columns, money_cols=()):
    """Pretty-print query rows as a simple aligned table."""
    widths = [len(c) for c in columns]
    formatted = []
    for row in rows:
        cells = []
        for i, val in enumerate(row):
            if i in money_cols and isinstance(val, (int, float)):
                cell = f"${val:,.0f}"
            else:
                cell = str(val)
            cells.append(cell)
            widths[i] = max(widths[i], len(cell))
        formatted.append(cells)

    header = "  ".join(c.ljust(widths[i]) for i, c in enumerate(columns))
    print(header)
    print("-" * len(header))
    for cells in formatted:
        print("  ".join(c.ljust(widths[i]) for i, c in enumerate(cells)))


def most_held_stocks(conn, limit=10):
    """Stocks held by the most funds, with total dollars across all funds."""
    print("\n=== MOST WIDELY-HELD STOCKS (by number of funds) ===")
    rows = conn.execute("""
        SELECT issuer,
               COUNT(DISTINCT cik) AS num_funds,
               SUM(value_usd)      AS total_value
        FROM holdings
        GROUP BY issuer
        ORDER BY num_funds DESC, total_value DESC
        LIMIT ?
    """, (limit,)).fetchall()
    _print_rows(rows, ["Issuer", "Funds", "Total Value"], money_cols={2})


def largest_positions(conn, limit=10):
    """The single biggest positions by dollar value across all funds."""
    print("\n=== LARGEST INDIVIDUAL POSITIONS (by value) ===")
    rows = conn.execute("""
        SELECT fund_name, issuer, value_usd
        FROM holdings
        ORDER BY value_usd DESC
        LIMIT ?
    """, (limit,)).fetchall()
    _print_rows(rows, ["Fund", "Issuer", "Value"], money_cols={2})


def fund_summary(conn):
    """Per-fund overview: number of positions and total portfolio value."""
    print("\n=== FUND SUMMARY ===")
    rows = conn.execute("""
        SELECT fund_name,
               COUNT(*)       AS positions,
               SUM(value_usd) AS portfolio_value
        FROM holdings
        GROUP BY cik
        ORDER BY portfolio_value DESC
    """).fetchall()
    _print_rows(rows, ["Fund", "Positions", "Portfolio Value"], money_cols={2})


def concentration(conn, limit=10):
    """Most concentrated funds: share of the portfolio in their top position."""
    print("\n=== PORTFOLIO CONCENTRATION (top holding as % of portfolio) ===")
    rows = conn.execute("""
        WITH totals AS (
            SELECT cik, SUM(value_usd) AS total
            FROM holdings
            GROUP BY cik
        ),
        tops AS (
            SELECT cik, MAX(value_usd) AS top_value
            FROM holdings
            GROUP BY cik
        )
        SELECT h.fund_name,
               h.issuer                                   AS top_holding,
               ROUND(100.0 * t.top_value / tt.total, 1)   AS pct_of_portfolio
        FROM tops t
        JOIN totals tt       ON t.cik = tt.cik
        JOIN holdings h      ON h.cik = t.cik AND h.value_usd = t.top_value
        GROUP BY t.cik
        ORDER BY pct_of_portfolio DESC
        LIMIT ?
    """, (limit,)).fetchall()
    _print_rows(rows, ["Fund", "Top Holding", "% of Portfolio"])


def run_all(conn):
    fund_summary(conn)
    most_held_stocks(conn)
    largest_positions(conn)
    concentration(conn)
