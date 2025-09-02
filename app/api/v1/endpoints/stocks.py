from fastapi import APIRouter, HTTPException, Query
from typing import List
import pandas as pd

from app.services.stock_service import get_sp500_tickers, get_historical_data
from app.api.v1.utils.cosine_similarity import find_similar_patterns, predict_next_day_return
from app.api.v1.schemas.stock import PredictionResponse, SimilarPattern

router = APIRouter()

@router.get("/tickers", response_model=List[str])
def list_tickers():
    """
    Get the list of S&P 500 tickers.
    """
    tickers = get_sp500_tickers()
    if not tickers:
        raise HTTPException(status_code=404, detail="Ticker list not found.")
    return tickers

@router.get("/{ticker}/history")
def get_stock_history(ticker: str, period: str = "1y"):
    """
    Get historical data for a specific stock.
    """
    try:
        data = get_historical_data([ticker], period=period)
        if data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for ticker {ticker}")
        # Convert timestamp index to string and data to dict
        data.index = data.index.strftime('%Y-%m-%d')
        return data.to_dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}/predict", response_model=PredictionResponse)
def predict_stock(
    ticker: str,
    period: str = "1y",
    window_size: int = 30,
    top_n: int = 10,
    tier: str = Query("lite", enum=["lite", "pro"])
):
    """
    Predict next day's return for a stock based on cosine similarity.
    - **tier='lite'**: Uses a smaller search space (100 tickers) for faster, less accurate results.
    - **tier='pro'**: Uses the full S&P 500 list for a more comprehensive search.
    """
    all_tickers = get_sp500_tickers()
    if not all_tickers:
        raise HTTPException(status_code=500, detail="Could not retrieve S&P 500 ticker list.")

    if tier == "lite":
        search_space = all_tickers[:100]
        used_tier = "lite"
    else: # pro
        search_space = all_tickers
        used_tier = "pro"

    if ticker not in search_space:
        search_space.append(ticker)

    similar_patterns_data, last_date, _ = find_similar_patterns(
        target_ticker=ticker,
        all_tickers=search_space,
        period=period,
        window_size=window_size,
        top_n=top_n
    )

    if isinstance(similar_patterns_data, str): # Error message returned
        return PredictionResponse(
            target_ticker=ticker,
            last_known_date=pd.to_datetime('today').date(),
            predicted_next_day_return=0,
            similar_patterns=[],
            tier=used_tier,
            error=similar_patterns_data
        )

    if not similar_patterns_data:
        return PredictionResponse(
            target_ticker=ticker,
            last_known_date=last_date.date(),
            predicted_next_day_return=0,
            similar_patterns=[],
            tier=used_tier,
            error="Could not find any similar patterns."
        )

    prediction = predict_next_day_return(similar_patterns_data)

    similar_patterns_response = [
        SimilarPattern(
            ticker=t,
            start_date=sd.date(),
            similarity=s,
            future_return=fr
        ) for t, sd, s, fr in similar_patterns_data
    ]

    return PredictionResponse(
        target_ticker=ticker,
        last_known_date=last_date.date(),
        predicted_next_day_return=prediction,
        similar_patterns=similar_patterns_response,
        tier=used_tier,
    )
