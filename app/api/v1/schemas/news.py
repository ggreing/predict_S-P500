from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class NewsArticle(BaseModel):
    id: str
    headline: str
    summary: str
    url: str
    source: str
    datetime: int

class NewsSentiment(BaseModel):
    headline: str
    fear_level: int
    reasoning: str

class NewsSentimentResponse(BaseModel):
    ticker: str
    articles_analyzed: int
    average_fear_level: float
    sentiments: List[NewsSentiment]
    error: Optional[str] = None
