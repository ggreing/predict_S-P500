import pandas as pd

def get_sp500_tickers():
    """
    Fetches the list of S&P 500 tickers from Wikipedia.

    Returns:
        list: A list of S&P 500 ticker symbols.
    """
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    tables = pd.read_html(url)
    sp500_table = tables[0]
    tickers = sp500_table['Symbol'].tolist()
    # Two tickers are BRK.B and BF.B, but read_html might read them as BRK.B and BF.B.
    # Let's clean them up.
    tickers = [ticker.replace(' ', '').replace('.', '-') for ticker in tickers]
    return tickers

if __name__ == "__main__":
    tickers = get_sp500_tickers()
    with open("sp500_tickers.txt", "w") as f:
        for ticker in tickers:
            f.write(f"{ticker}\n")
    print(f"Successfully saved {len(tickers)} S&P 500 tickers to sp500_tickers.txt")
