from flask import Flask, render_template, request
from stock_helpers import get_stock_data
from stock_list import load_stocks

app = Flask(__name__)


@app.route('/')
def index():

    ticker_A = request.args.get("ticker_A", "").strip().upper()
    ticker_B = request.args.get("ticker_B", "").strip().upper()
    periods = request.args.get("periods", "1y").strip()

    if not ticker_A or not ticker_B:
        metrics = {"error": "Please enter two stock tickers."}
        stocks = load_stocks().to_dict("records")
    elif ticker_A == ticker_B:
        metrics = {"error": "Please enter two different tickers."}
        stocks = load_stocks().to_dict("records")
    else:
        metrics = get_stock_data(ticker_A, ticker_B, periods)
        stocks = load_stocks().to_dict("records")
    return render_template("index.html", metrics=metrics, ticker_A=ticker_A, ticker_B=ticker_B, periods=periods, stocks=stocks)

if __name__ == "__main__":
    app.run(debug=True, port=5001)

    