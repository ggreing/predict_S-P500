from fastapi import APIRouter, HTTPException
from typing import List

from app.services.news_service import get_company_news
from app.api.v1.utils.news_analyzer import analyze_news_sentiment
from app.api.v1.schemas.news import NewsSentimentResponse, NewsSentiment

router = APIRouter()

@router.get("/{ticker}/sentiment", response_model=NewsSentimentResponse)
def get_news_sentiment(ticker: str):
    """
    Get news sentiment analysis for a given stock ticker.
    """
    news_articles = get_company_news(ticker)

    if not news_articles:
        return NewsSentimentResponse(
            ticker=ticker,
            articles_analyzed=0,
            average_fear_level=0.0,
            sentiments=[],
            error="No recent news found for this ticker."
        )

    sentiments = []
    total_fear_level = 0

    # Analyze the first 5 articles for performance (Lite version feature)
    articles_to_analyze = news_articles[:5]

    for article in articles_to_analyze:
        headline = article.get("headline")
        if headline:
            sentiment_result = analyze_news_sentiment(headline)
            sentiments.append(
                NewsSentiment(
                    headline=headline,
                    fear_level=sentiment_result.get("fear_level", 5),
                    reasoning=sentiment_result.get("reasoning", "N/A")
                )
            )
            total_fear_level += sentiment_result.get("fear_level", 5)

    average_fear = total_fear_level / len(sentiments) if sentiments else 0.0

    return NewsSentimentResponse(
        ticker=ticker,
        articles_analyzed=len(sentiments),
        average_fear_level=average_fear,
        sentiments=sentiments
    )
