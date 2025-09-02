from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import date

class Stock(BaseModel):
    ticker: str
    data: Dict[str, float]

class Prediction(BaseModel):
    ticker: str
    prediction_date: date
    predicted_return: float
    message: str

class SimilarPattern(BaseModel):
    ticker: str
    start_date: date
    similarity: float
    future_return: float

class PredictionResponse(BaseModel):
    target_ticker: str
    last_known_date: date
    predicted_next_day_return: float
    similar_patterns: List[SimilarPattern]
    tier: str
    error: Optional[str] = None
