"""
Fetches and parses 13F-HR filings from SEC EDGAR.

A 13F-HR filing discloses the US equity holdings of an institutional investment
manager. For each filing we locate its "information table" XML and parse out the
individual holdings (issuer, CUSIP, market value, share count).
"""

import time
import json
import urllib.request
import xml.etree.ElementTree as ET

import config

SEC_BASE = "https://www.sec.gov"
SEC_DATA = "https://data.sec.gov"


def _get(url):
    """GET a URL with the required SEC User-Agent header; return raw bytes."""
    req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    # SEC asks callers to stay under ~10 requests/sec; be a good citizen.
    time.sleep(0.2)
    return data


def get_recent_13f_filings(cik, limit):
    """Return up to `limit` recent 13F-HR filings for a CIK.

    Each item is a dict with the filing date and accession number.
    """
    cik10 = str(cik).zfill(10)
    url = f"{SEC_DATA}/submissions/CIK{cik10}.json"
    data = json.loads(_get(url))

    recent = data["filings"]["recent"]
    filings = []
    for form, date, accession in zip(
        recent["form"], recent["filingDate"], recent["accessionNumber"]
    ):
        if form == "13F-HR":
            filings.append({"date": date, "accession": accession})
            if len(filings) >= limit:
                break
    return filings


def _find_info_table_url(cik, accession):
    """Locate the information-table XML inside a filing's folder."""
    cik_nozero = str(int(cik))  # folder uses the CIK without leading zeros
    acc_nodash = accession.replace("-", "")
    folder = f"{SEC_BASE}/Archives/edgar/data/{cik_nozero}/{acc_nodash}"

    index = json.loads(_get(f"{folder}/index.json"))
    xml_files = [
        item["name"]
        for item in index["directory"]["item"]
        if item["name"].lower().endswith(".xml")
    ]

    # The cover page is primary_doc.xml; the holdings live in the OTHER xml file.
    for name in xml_files:
        if "primary_doc" not in name.lower():
            return f"{folder}/{name}"
    return None


def _tag(element):
    """Return an element's tag without its XML namespace prefix."""
    return element.tag.split("}")[-1]


def parse_info_table(xml_bytes, value_in_thousands):
    """Parse an information-table XML into a list of holding dicts.

    `value_in_thousands`: 13F `value` was reported in thousands of dollars before
    2023 and in whole dollars from 2023 on. We normalize everything to dollars.
    """
    root = ET.fromstring(xml_bytes)
    holdings = []

    for info in root:
        if _tag(info) != "infoTable":
            continue
        row = {"issuer": None, "cusip": None, "value": 0, "shares": 0}
        for field in info:
            name = _tag(field)
            if name == "nameOfIssuer":
                row["issuer"] = (field.text or "").strip()
            elif name == "cusip":
                row["cusip"] = (field.text or "").strip()
            elif name == "value":
                row["value"] = int(float(field.text or 0))
            elif name == "shrsOrPrnAmt":
                for sub in field:
                    if _tag(sub) == "sshPrnamt":
                        row["shares"] = int(float(sub.text or 0))
        if value_in_thousands:
            row["value"] *= 1000
        holdings.append(row)
    return holdings


def fetch_fund_holdings(cik, limit):
    """High-level: return (filing_date, holdings[]) tuples for a fund."""
    results = []
    for filing in get_recent_13f_filings(cik, limit):
        info_url = _find_info_table_url(cik, filing["accession"])
        if not info_url:
            continue
        xml_bytes = _get(info_url)
        # Filings for periods before 2023 report value in thousands of dollars.
        value_in_thousands = filing["date"] < "2023-01-01"
        holdings = parse_info_table(xml_bytes, value_in_thousands)
        results.append((filing["date"], holdings))
    return results
