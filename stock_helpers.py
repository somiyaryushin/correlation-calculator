
import pandas as pd
import yfinance as yf


def get_stock_data(ticker_A, ticker_B, periods):
    try:
        data = yf.download(
            tickers=[ticker_A, ticker_B],
            period=periods,
            interval="1d",
            auto_adjust=True,
            progress=False,
        )
    except Exception as e:
        return {"error": f"Download failed: {e}"}
    
    if data.empty:
        return {"error": "Error: no data returned for these tickers."}
    
    prices = data["Close"]
    
    missing = prices.columns[prices.isna().all()]
    if len(missing) > 0:
        return {"error": f"Error: no data found for: {', '.join(missing)}"}
    
    cleaned_prices = prices.dropna()
    returns = cleaned_prices.pct_change().dropna()
    normalized_prices = cleaned_prices / cleaned_prices.iloc[0] * 100
    dates = normalized_prices.index.strftime("%Y-%m-%d").tolist()
    series_A = normalized_prices[ticker_A].tolist()
    series_B = normalized_prices[ticker_B].tolist()

    std_A = returns[ticker_A].std()
    std_B = returns[ticker_B].std()
    covariance = returns[ticker_A].cov(returns[ticker_B])
    correlation = round(float(covariance / (std_A * std_B)), 6)

    if len(returns) < 2:
        return {"error": "Error: Not enough data to calculate correlation. Please try a longer time period."}

    return {"std_A": round(float(std_A), 6), "std_B": round(float(std_B), 6), "covariance": round(float(covariance), 6), "correlation": correlation, "dates": dates, "series_A": series_A, "series_B": series_B, "ticker_A": ticker_A, "ticker_B": ticker_B, "period": periods}