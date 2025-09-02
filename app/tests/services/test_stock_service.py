import pytest
from unittest.mock import patch, mock_open
import pandas as pd
from app.services.stock_service import get_sp500_tickers, get_historical_data

def test_get_sp500_tickers_success():
    """
    Test successful retrieval of tickers from a file.
    """
    mock_file_content = "AAPL\nGOOG\nMSFT"
    with patch("builtins.open", mock_open(read_data=mock_file_content)) as mock_file:
        tickers = get_sp500_tickers()
        assert tickers == ["AAPL", "GOOG", "MSFT"]
        mock_file.assert_called_once_with("sp500_tickers.txt", "r")

def test_get_sp500_tickers_file_not_found():
    """
    Test handling of FileNotFoundError.
    """
    with patch("builtins.open", mock_open()) as mock_file:
        mock_file.side_effect = FileNotFoundError
        tickers = get_sp500_tickers()
        assert tickers == []

@patch('yfinance.download')
def test_get_historical_data(mock_download):
    """
    Test fetching historical data using yfinance, with yfinance being mocked.
    """
    # Create a sample DataFrame to be returned by the mock
    sample_data = pd.DataFrame({
        ('Adj Close', 'AAPL'): [150.0, 151.0],
        ('Close', 'AAPL'): [150.0, 151.0],
        ('High', 'AAPL'): [152.0, 152.0],
        ('Low', 'AAPL'): [149.0, 150.0],
        ('Open', 'AAPL'): [149.0, 151.0],
        ('Volume', 'AAPL'): [1000000, 1200000]
    })
    mock_download.return_value = sample_data

    tickers = ["AAPL"]
    data = get_historical_data(tickers)

    # Check that yf.download was called with the correct arguments
    mock_download.assert_called_once_with(tickers, period="1y", interval="1d")

    # Check that the returned data is what we expect
    assert not data.empty
    assert 'AAPL' in data['Close'].columns
    assert data['Close']['AAPL'].iloc[0] == 150.0
