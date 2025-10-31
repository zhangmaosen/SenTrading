"""
Fundamental data tools wrapping vendor implementations.
Used by agents for company financial analysis.
"""

from typing import Annotated
from dataflows import route_to_vendor


def get_fundamentals(
    ticker: Annotated[str, "ticker symbol"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """
    Retrieve comprehensive fundamental data for a ticker.
    Uses the configured fundamental_data vendor with intelligent fallback.
    
    Returns company overview, ratios, and key metrics.
    """
    return route_to_vendor("get_fundamentals", ticker, curr_date)


def get_balance_sheet(
    ticker: Annotated[str, "ticker symbol"],
    freq: Annotated[str, "reporting frequency: annual/quarterly"] = "quarterly",
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"] = None,
) -> str:
    """
    Retrieve balance sheet data for a ticker.
    
    Args:
        ticker: Ticker symbol
        freq: Reporting frequency (annual or quarterly)
        curr_date: Current date (for context)
    
    Returns:
        Balance sheet data in CSV format
    """
    return route_to_vendor("get_balance_sheet", ticker, freq, curr_date)


def get_cashflow(
    ticker: Annotated[str, "ticker symbol"],
    freq: Annotated[str, "reporting frequency: annual/quarterly"] = "quarterly",
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"] = None,
) -> str:
    """
    Retrieve cash flow statement for a ticker.
    
    Args:
        ticker: Ticker symbol
        freq: Reporting frequency (annual or quarterly)
        curr_date: Current date (for context)
    
    Returns:
        Cash flow statement data in CSV format
    """
    return route_to_vendor("get_cashflow", ticker, freq, curr_date)


def get_income_statement(
    ticker: Annotated[str, "ticker symbol"],
    freq: Annotated[str, "reporting frequency: annual/quarterly"] = "quarterly",
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"] = None,
) -> str:
    """
    Retrieve income statement for a ticker.
    
    Args:
        ticker: Ticker symbol
        freq: Reporting frequency (annual or quarterly)
        curr_date: Current date (for context)
    
    Returns:
        Income statement data in CSV format
    """
    return route_to_vendor("get_income_statement", ticker, freq, curr_date)
