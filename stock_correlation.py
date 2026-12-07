import pandas as pd
import yfinance as yf

ticker_A = "KO"
ticker_B = "PEP"

try:
    data = yf.download(
        tickers=[ticker_A, ticker_B],
        period="1y",
        interval="1d",
        auto_adjust=True,
        progress=False,
    )
except Exception as e:
    print(f"Download failed: {e}")
    exit(1)

if data.empty:
    print("Error: no data returned for these tickers.")
    exit(1)

prices = data["Close"]

missing = prices.columns[prices.isna().all()]
if len(missing) > 0:
    print(f"Error: no data found for: {', '.join(missing)}")
    exit(1)

cleaned_prices = prices.dropna()
returns = cleaned_prices.pct_change().dropna()

normalized_prices = cleaned_prices / cleaned_prices.iloc[0] * 100

std_A = returns[ticker_A].std()
std_B = returns[ticker_B].std()
covariance = returns[ticker_A].cov(returns[ticker_B])
correlation = round(covariance / (std_A * std_B), 4)

print(returns.head())
print(round(std_A, 4), round(std_B, 4))
print(round(covariance, 4))
print(correlation)