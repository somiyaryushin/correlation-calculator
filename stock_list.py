import io
import os
import time
from pathlib import Path

import pandas as pd
import requests

STOCKS_FILE = Path(__file__).parent / "stocks.csv"
MAX_AGE_DAYS = 7

CSV_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
WIKI_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
HEADERS = {"User-Agent": "Mozilla/5.0 (stock-compare learning project)"}

INTERNATIONAL = [
    ("SAP.DE", "SAP (Germany)"),
    ("SIE.DE", "Siemens (Germany)"),
    ("ALV.DE", "Allianz (Germany)"),
    ("ASML.AS", "ASML (Netherlands)"),
    ("MC.PA", "LVMH (France)"),
    ("OR.PA", "L'Oreal (France)"),
    ("AIR.PA", "Airbus (France)"),
    ("SHEL.L", "Shell (UK)"),
    ("AZN.L", "AstraZeneca (UK)"),
    ("HSBA.L", "HSBC (UK)"),
    ("ULVR.L", "Unilever (UK)"),
    ("NESN.SW", "Nestle (Switzerland)"),
    ("NOVN.SW", "Novartis (Switzerland)"),
    ("ROG.SW", "Roche (Switzerland)"),
    ("7203.T", "Toyota (Japan)"),
    ("6758.T", "Sony (Japan)"),
    ("7974.T", "Nintendo (Japan)"),
    ("9984.T", "SoftBank Group (Japan)"),
    ("005930.KS", "Samsung Electronics (South Korea)"),
    ("0700.HK", "Tencent (Hong Kong)"),
    ("RY.TO", "Royal Bank of Canada (Canada)"),
    ("SHOP.TO", "Shopify (Canada)"),
    ("BHP.AX", "BHP Group (Australia)"),
    ("OTP.BD", "OTP Bank (Hungary)"),
    ("MOL.BD", "MOL Group (Hungary)"),
    ("RICHTER.BD", "Gedeon Richter (Hungary)"),
]


def _clean(table, symbol_col, name_col):
    return pd.DataFrame(
        {
            "ticker": table[symbol_col].astype(str).str.strip().str.replace(".", "-", regex=False),
            "name": table[name_col].astype(str).str.strip(),
            "market": "S&P 500",
        }
    )


def _fetch_from_csv():
    response = requests .get(CSV_URL, headers=HEADERS, timeout=20)
    response.raise_for_status()
    table = pd.read_csv(io.StringIO(response.text))
    return _clean(table, "Symbol", "Security")


def _fetch_from_wikipedia():
    response = requests.get(WIKI_URL, headers=HEADERS, timeout=20)
    response.raise_for_status()
    table = pd.read_html(io.StringIO(response.text))[0]  
    return _clean(table, "Symbol", "Security")


def fetch_sp500():
    errors = []
    for source in (_fetch_from_csv, _fetch_from_wikipedia):
        try:
            result = source()
            if len(result) > 400:
                return result
            errors.append(f"{source.__name__}: only {len(result)} rows")
        except Exception as e:
            errors.append(f"{source.__name__}: {e}")
    raise RuntimeError("All sources failed: " + " | ".join(errors))


def _international():
    table = pd.DataFrame(INTERNATIONAL, columns=["ticker", "name"])
    table["market"] = "International"
    return table


def refresh_stocks():
    combined = pd.concat([fetch_sp500(), _international()], ignore_index=True)
    combined = combined.drop_duplicates(subset="ticker").sort_values("ticker")

    temp_file = STOCKS_FILE.with_suffix(".tmp")
    combined.to_csv(temp_file, index=False)
    os.replace(temp_file, STOCKS_FILE)
    return combined


def _is_stale():
    if not STOCKS_FILE.exists():
        return True
    age_days = (time.time() - STOCKS_FILE.stat().st_mtime) / 86400
    return age_days > MAX_AGE_DAYS


def load_stocks():
    if _is_stale():
        try:
            return refresh_stocks()
        except Exception as e:
            print(f"Could not refresh the stock list: {e}")

    if STOCKS_FILE.exists():
        return pd.read_csv(STOCKS_FILE)

    return _international()


if __name__ == "__main__":
    table = refresh_stocks()
    print(f"Saved {len(table)} stocks to {STOCKS_FILE}")
    print(table["market"].value_counts())
    print(table.head())
