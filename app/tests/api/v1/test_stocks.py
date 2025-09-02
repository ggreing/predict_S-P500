import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import pandas as pd
from datetime import date

# It's important to set up the app for the TestClient
from app.main import app

client = TestClient(app)

@patch('app.api.v1.endpoints.stocks.get_sp500_tickers')
def test_list_tickers_success(mock_get_tickers):
    """
    Test the /tickers endpoint for successful response.
    """
    mock_get_tickers.return_value = ["AAPL", "GOOG"]
    response = client.get("/api/v1/stocks/tickers")
    assert response.status_code == 200
    assert response.json() == ["AAPL", "GOOG"]

@patch('app.api.v1.endpoints.stocks.get_sp500_tickers')
def test_list_tickers_not_found(mock_get_tickers):
    """
    Test the /tickers endpoint when no tickers are found.
    """
    mock_get_tickers.return_value = []
    response = client.get("/api/v1/stocks/tickers")
    assert response.status_code == 404
    assert response.json() == {"detail": "Ticker list not found."}

@patch('app.api.v1.endpoints.stocks.get_historical_data')
def test_get_stock_history_success(mock_get_data):
    """
    Test the /{ticker}/history endpoint for successful response.
    """
    # Fix: Use a DatetimeIndex for the sample DataFrame
    sample_df = pd.DataFrame(
        {'Close': [150.0]},
        index=pd.to_datetime(['2023-01-01'])
    )
    mock_get_data.return_value = sample_df

    response = client.get("/api/v1/stocks/AAPL/history")

    assert response.status_code == 200
    json_response = response.json()
    assert "Close" in json_response
    # The key in the JSON will be the string representation of the date
    assert json_response["Close"]["2023-01-01"] == 150.0


@patch('app.api.v1.endpoints.stocks.find_similar_patterns')
@patch('app.api.v1.endpoints.stocks.predict_next_day_return')
@patch('app.api.v1.endpoints.stocks.get_sp500_tickers')
def test_predict_stock_success(mock_get_tickers, mock_predict, mock_find_patterns):
    """
    Test the /{ticker}/predict endpoint for a successful prediction.
    """
    mock_get_tickers.return_value = ["AAPL", "GOOG", "MSFT"]
    mock_find_patterns.return_value = ([("GOOG", pd.to_datetime("2023-01-01"), 0.95, 0.01)], pd.to_datetime("2024-01-01"), [1,2,3])
    mock_predict.return_value = 0.01

    response = client.get("/api/v1/stocks/AAPL/predict")

    assert response.status_code == 200
    json_response = response.json()
    assert json_response["target_ticker"] == "AAPL"
    assert json_response["predicted_next_day_return"] == 0.01
    assert len(json_response["similar_patterns"]) == 1
    assert json_response["similar_patterns"][0]["ticker"] == "GOOG"
    assert json_response["tier"] == "lite" # Default tier
    assert json_response["error"] is None

@patch('app.api.v1.endpoints.stocks.get_sp500_tickers')
def test_predict_stock_no_patterns_found(mock_get_tickers):
    """
    Test the /{ticker}/predict endpoint when no similar patterns are found.
    """
    mock_get_tickers.return_value = ["AAPL", "GOOG"]
    # Mock find_similar_patterns to return an empty list
    with patch('app.api.v1.endpoints.stocks.find_similar_patterns', return_value=([], pd.to_datetime("2024-01-01"), [])):
        response = client.get("/api/v1/stocks/AAPL/predict")
        assert response.status_code == 200
        json_response = response.json()
        assert json_response["error"] == "Could not find any similar patterns."
        assert len(json_response["similar_patterns"]) == 0
