"""Configuration: the funds to track and your SEC contact string."""

# The SEC requires a User-Agent header identifying who is making requests
# Replace this with your own name and email before running (SEC policy)
# Example: "Jane Doe jane@example.com"
USER_AGENT = "name example@gmail.com"

# Institutional investors to track, by SEC CIK (Central Index Key).
# These are commonly-cited CIKs for well-known funds; verify any on EDGAR
# (https://www.sec.gov/cgi-bin/browse-edgar) if a fund returns no data.
FUNDS = {
    "0001067983": "Berkshire Hathaway (Warren Buffett)",
    "0001649339": "Scion Asset Management (Michael Burry)",
    "0001037389": "Renaissance Technologies",
    "0001423053": "Citadel Advisors",
    "0001350694": "Bridgewater Associates",
}

# How many of the most recent 13F-HR filings to pull per fund (1 = latest only)
FILINGS_PER_FUND = 1

# Where the SQLite database file is written.
DB_PATH = "holdings.db"
