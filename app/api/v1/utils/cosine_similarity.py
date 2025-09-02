import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from app.services.stock_service import get_historical_data, get_sp500_tickers

def find_similar_patterns(target_ticker, all_tickers, period="5y", window_size=30, top_n=10):
    """
    Finds historical stock patterns similar to the target stock's recent pattern.

    Args:
        target_ticker (str): The ticker symbol of the target stock.
        all_tickers (list): A list of all ticker symbols to search through.
        period (str): The historical data period to consider.
        window_size (int): The size of the pattern window (in days).
        top_n (int): The number of top similar patterns to return.

    Returns:
        list: A list of tuples, each containing (ticker, start_date, similarity, future_return),
              sorted by similarity.
    """
    # 1. Fetch historical data for all tickers
    all_data = get_historical_data(all_tickers, period=period)

    if all_data.empty:
        return "Error: Could not download any historical data.", None, None

    # We need to handle multi-level columns from yfinance download
    close_prices = all_data['Close']

    # 2. Get the recent pattern for the target ticker
    if target_ticker not in close_prices.columns:
        # Try to find a variation of the ticker name
        if target_ticker.replace('.', '-') in close_prices.columns:
            target_ticker = target_ticker.replace('.', '-')
        else:
            return f"Error: No data for target ticker {target_ticker}", None, None

    target_series = close_prices[target_ticker].dropna()
    if len(target_series) < window_size:
        return f"Error: Not enough data for target ticker {target_ticker} to form a pattern of size {window_size}", None, None

    target_pattern = target_series.iloc[-window_size:].values

    # Normalize the target pattern to focus on shape, not absolute price
    target_pattern_normalized = (target_pattern - np.mean(target_pattern)) / np.std(target_pattern)
    target_pattern_reshaped = target_pattern_normalized.reshape(1, -1)

    similarities = []

    # 3. Slide a window across the historical data of all stocks
    for ticker in close_prices.columns:
        ticker_prices = close_prices[ticker].dropna()

        if len(ticker_prices) < window_size * 2: # Need enough data for at least one comparison and future return
            continue

        # Ensure we don't compare the pattern with itself
        # We search in data up to the point before the current pattern starts
        search_space_end = len(ticker_prices) - window_size if ticker == target_ticker else len(ticker_prices)

        for i in range(search_space_end - window_size -1): # -1 to have a future price
            historical_window = ticker_prices.iloc[i:i + window_size].values

            if len(historical_window) < window_size:
                continue

            # Normalize the historical pattern
            historical_pattern_normalized = (historical_window - np.mean(historical_window)) / np.std(historical_window)
            historical_pattern_reshaped = historical_pattern_normalized.reshape(1, -1)

            # 4. Calculate cosine similarity
            sim = cosine_similarity(target_pattern_reshaped, historical_pattern_reshaped)[0][0]

            # 5. Store the result along with the future return
            future_price_start = ticker_prices.iloc[i + window_size -1]
            future_price_end = ticker_prices.iloc[i + window_size]
            future_return = (future_price_end - future_price_start) / future_price_start

            start_date = ticker_prices.index[i]
            similarities.append((ticker, start_date, sim, future_return))

    # 6. Sort by similarity and get the top N
    similarities.sort(key=lambda x: x[2], reverse=True)

    return similarities[:top_n], close_prices.index[-1], target_pattern


def predict_next_day_return(similar_patterns):
    """
    Predicts the next day's return based on similar historical patterns.
    """
    if not similar_patterns:
        return 0.0

    avg_future_return = np.mean([item[3] for item in similar_patterns])
    return avg_future_return

if __name__ == '__main__':
    # Example usage:
    all_tickers = get_sp500_tickers()
    if all_tickers:
        # Use a smaller set of tickers for the example to run faster
        sample_tickers = all_tickers[:20]
        target = sample_tickers[0] # Use the first ticker from the sample list
        print(f"Finding similar patterns for {target} among {len(sample_tickers)} tickers...")

        similar_patterns, last_date, target_pattern_data = find_similar_patterns(target, sample_tickers, period="1y")

        if isinstance(similar_patterns, str):
             print(similar_patterns)
        elif similar_patterns:
            print(f"\nTop {len(similar_patterns)} most similar patterns to {target}'s recent performance (ending on {last_date.date()}):")
            for ticker, start_date, sim, future_ret in similar_patterns:
                print(f"  - Ticker: {ticker}, Date: {start_date.date()}, Similarity: {sim:.4f}, Next Day Return: {future_ret:+.4f}")

            prediction = predict_next_day_return(similar_patterns)
            print(f"\nPredicted next day return for {target}: {prediction:+.4f}%")
        else:
            print("No similar patterns found.")
    else:
        print("Ticker list not found.")
