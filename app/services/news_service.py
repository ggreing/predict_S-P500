import finnhub
from app.core.config import settings
from datetime import datetime, timedelta

def get_company_news(ticker: str):
    """
    Fetches company news for a given ticker from Finnhub.
    """
    try:
        finnhub_client = finnhub.Client(api_key=settings.FINNHUB_API_KEY)
        # Fetch news for the last 7 days
        today = datetime.now()
        seven_days_ago = today - timedelta(days=7)

        start_date = seven_days_ago.strftime("%Y-%m-%d")
        end_date = today.strftime("%Y-%m-%d")

        news = finnhub_client.company_news(ticker, _from=start_date, to=end_date)
        return news
    except Exception as e:
        print(f"An error occurred while fetching news for {ticker}: {e}")
        return []

if __name__ == "__main__":
    # Example usage
    sample_ticker = "AAPL"
    news_articles = get_company_news(sample_ticker)
    if news_articles:
        print(f"Found {len(news_articles)} news articles for {sample_ticker}:")
        for article in news_articles[:5]: # Print first 5
            print(f"- {article['datetime']}: {article['headline']}")
    else:
        print(f"No news found for {sample_ticker}")
