"""
News and sentiment data tools wrapping vendor implementations.
Used by agents for market sentiment analysis.
"""

from typing import Annotated
from dataflows import route_to_vendor


def get_news(
    ticker: Annotated[str, "Ticker symbol"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
) -> str:
    """
    Retrieve news data for a given ticker.
    Uses the configured news_data vendor with intelligent fallback.
    
    Args:
        ticker: Ticker symbol
        start_date: Start date for news search
        end_date: End date for news search
    
    Returns:
        News articles and sentiment data
    """
    return route_to_vendor("get_news", ticker, start_date, end_date)


def get_global_news(
    curr_date: Annotated[str, "Current date in yyyy-mm-dd format"],
    look_back_days: Annotated[int, "Number of days to look back"] = 7,
    limit: Annotated[int, "Maximum number of articles to return"] = 5,
) -> str:
    """
    Retrieve global market news.
    Uses the configured news_data vendor with intelligent fallback.
    
    Args:
        curr_date: Current date
        look_back_days: How many days back to search
        limit: Maximum number of articles
    
    Returns:
        Global news and market sentiment data
    """
    return route_to_vendor("get_global_news", curr_date, look_back_days, limit)


def get_insider_sentiment(
    ticker: Annotated[str, "ticker symbol for the company"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """
    Retrieve insider sentiment data.
    
    Args:
        ticker: Ticker symbol
        curr_date: Current date
    
    Returns:
        Insider sentiment scores and statistics
    """
    return route_to_vendor("get_insider_sentiment", ticker, curr_date)


def get_insider_transactions(
    ticker: Annotated[str, "ticker symbol"],
) -> str:
    """
    Retrieve insider transaction history.
    
    Args:
        ticker: Ticker symbol
    
    Returns:
        Recent insider transactions
    """
    return route_to_vendor("get_insider_transactions", ticker)


def get_earnings_call_transcript(
    symbol: Annotated[str, "Stock ticker symbol (e.g., 'IBM')"],
    quarter: Annotated[str, "Fiscal quarter in YYYYQM format (e.g., '2024Q1')"],
) -> str:
    """
    Retrieve earnings call transcript for a given company and quarter.
    
    Args:
        symbol: Stock ticker symbol
        quarter: Fiscal quarter in YYYYQM format
    
    Returns:
        Earnings call transcript with LLM-based sentiment signals
    """
    return route_to_vendor("get_earnings_call_transcript", symbol, quarter)
