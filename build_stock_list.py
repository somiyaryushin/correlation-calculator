import io
import pandas as pd
import requests

WIKI_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
OUTPUT_FILE = "stocks.csv"

# Wikipedia blocks requests that don't identify themselves, so we send a User-Agent.
HEADERS = {"User-Agent": "Mozilla/5.0 (stock-compare learning project)"}

# International stocks. The part after the dot is Yahoo Finance's exchange suffix:
#   .DE = Germany (Xetra)   .AS = Amsterdam   .PA = Paris    .L  = London
#   .SW = Switzerland       .T  = Tokyo       .HK = Hong Kong .KS = Korea
#   .TO = Toronto           .AX = Australia   .BD = Budapest  .TW = Taiwan
# Yahoo occasionally changes or delists symbols, so test any you care about.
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


def fetch_sp500():
    """Download the S&P 500 table and return a DataFrame with ticker, name, market."""
    response = requests.get(WIKI_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()  # raises an error for 403, 404, and so on

    # read_html returns a LIST of every table on the page; the first is the S&P 500 table.
    tables = pd.read_html(io.StringIO(response.text))
    sp500 = tables[0]

    result = pd.DataFrame(
        {
            "ticker": sp500["Symbol"].astype(str).str.strip().str.replace(".", "-", regex=False),
            "name": sp500["Security"].astype(str).str.strip(),
            "market": "S&P 500",
        }
    )
    return result


def build_international():
    """Turn the hand-written list above into a DataFrame."""
    result = pd.DataFrame(INTERNATIONAL, columns=["ticker", "name"])
    result["market"] = "International"
    return result


def main():
    try:
        sp500 = fetch_sp500()
    except ImportError as e:
        print(f"Missing package: {e}")
        print("Try:  pip install lxml")
        return
    except Exception as e:
        print(f"Could not download the S&P 500 list: {e}")
        print("Check your internet connection and try again.")
        return

    international = build_international()

    # Stack the two tables on top of each other, drop repeats, and sort by ticker.
    combined = pd.concat([sp500, international], ignore_index=True)
    combined = combined.drop_duplicates(subset="ticker").sort_values("ticker")

    combined.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved {len(combined)} stocks to {OUTPUT_FILE}")
    print(f"  S&P 500:       {len(sp500)}")
    print(f"  International: {len(international)}")
    print()
    print(combined.head())


if __name__ == "__main__":
    main()
