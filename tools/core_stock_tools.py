"""
Core stock data tools wrapping vendor implementations.
Used by agents for OHLCV price data retrieval.
"""

from typing import Annotated
from dataflows import route_to_vendor


def get_stock_data(
    symbol: Annotated[str, "ticker symbol of the company"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
) -> str:
    """
    Retrieve stock price data (OHLCV) for a given ticker symbol.
    Uses the configured core_stock_apis vendor with intelligent fallback.
    
    Args:
        symbol: Ticker symbol (e.g., AAPL, TSLA)
        start_date: Start date in yyyy-mm-dd format
        end_date: End date in yyyy-mm-dd format
    
    Returns:
        CSV-formatted string containing OHLCV data
    """
    return route_to_vendor("get_stock_data", symbol, start_date, end_date)
