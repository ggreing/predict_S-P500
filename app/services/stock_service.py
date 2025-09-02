import yfinance as yf
import pandas as pd

def get_sp500_tickers():
    """
    Reads the list of S&P 500 tickers from the sp500_tickers.txt file.

    Returns:
        list: A list of S&P 500 ticker symbols.
    """
    try:
        with open("sp500_tickers.txt", "r") as f:
            tickers = [line.strip() for line in f.readlines()]
        return tickers
    except FileNotFoundError:
        # If the file is not found, we can try to generate it.
        # For now, we'll just return an empty list.
        # In a real application, we might call the get_sp500.py script.
        return []

def get_historical_data(tickers, period="1y", interval="1d"):
    """
    Fetches historical stock data for a list of tickers.

    Args:
        tickers (list): A list of ticker symbols.
        period (str): The period for which to download data (e.g., "1y", "5y", "max").
        interval (str): The data interval (e.g., "1d", "1wk", "1mo").

    Returns:
        pandas.DataFrame: A DataFrame containing the historical data.
    """
    data = yf.download(tickers, period=period, interval=interval)
    return data

if __name__ == "__main__":
    # Example usage:
    sp500_tickers = get_sp500_tickers()
    if sp500_tickers:
        # Fetch data for the first 5 tickers as an example
        sample_tickers = sp500_tickers[:5]
        print(f"Fetching data for: {sample_tickers}")
        historical_data = get_historical_data(sample_tickers)
        print(historical_data.head())
    else:
        print("Ticker list not found. Please run get_sp500.py first.")
