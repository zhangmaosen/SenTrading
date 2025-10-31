"""
Technical indicators tools wrapping vendor implementations.
Used by agents for technical analysis.
"""

from typing import Annotated
from dataflows import route_to_vendor


def get_indicators(
    symbol: Annotated[str, "ticker symbol of the company"],
    indicator: Annotated[str, "technical indicator name"],
    curr_date: Annotated[str, "current trading date, yyyy-mm-dd"],
    look_back_days: Annotated[int, "number of days to look back"] = 30,
) -> str:
    """
    Retrieve technical indicators for a stock.
    Uses the configured technical_indicators vendor with intelligent fallback.
    
    Supported indicators:
    - close_50_sma: 50-day Simple Moving Average
    - close_200_sma: 200-day Simple Moving Average
    - close_10_ema: 10-day Exponential Moving Average
    - macd: Moving Average Convergence Divergence
    - rsi: Relative Strength Index
    - boll: Bollinger Bands
    - atr: Average True Range
    
    Args:
        symbol: Ticker symbol
        indicator: Indicator name
        curr_date: Current trading date
        look_back_days: Lookback period in days
    
    Returns:
        Formatted indicator values with description
    """
    return route_to_vendor("get_indicators", symbol, indicator, curr_date, look_back_days)
