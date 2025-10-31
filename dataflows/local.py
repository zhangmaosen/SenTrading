"""
Local data vendor implementation for cached/offline data sources.
"""

from typing import Annotated
from datetime import datetime
from dateutil.relativedelta import relativedelta


def get_YFin_data(
    symbol: Annotated[str, "ticker symbol of the company"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
) -> str:
    """Fetch local cached stock data."""
    # This would read from local CSV cache in production
    return f"Local data for {symbol} from {start_date} to {end_date}"


def get_finnhub_news(
    query: Annotated[str, "Search query or ticker symbol"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
) -> str:
    """Fetch news from local Finnhub cache."""
    return f"Local Finnhub news for {query} from {start_date} to {end_date}"


def get_reddit_company_news(
    query: Annotated[str, "Search query or ticker symbol"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
) -> str:
    """Fetch company news from local Reddit cache."""
    return f"Local Reddit news for {query} from {start_date} to {end_date}"


def get_finnhub_company_insider_sentiment(
    ticker: Annotated[str, "ticker symbol for the company"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """Fetch insider sentiment from local Finnhub cache."""
    return f"Local Finnhub insider sentiment for {ticker} on {curr_date}"


def get_finnhub_company_insider_transactions(
    ticker: Annotated[str, "ticker symbol"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """Fetch insider transactions from local Finnhub cache."""
    return f"Local Finnhub insider transactions for {ticker} on {curr_date}"


def get_simfin_balance_sheet(
    ticker: Annotated[str, "ticker symbol"],
    freq: Annotated[str, "reporting frequency: annual / quarterly"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """Fetch balance sheet from local SimFin cache."""
    return f"Local SimFin balance sheet for {ticker} ({freq}) on {curr_date}"


def get_simfin_cashflow(
    ticker: Annotated[str, "ticker symbol"],
    freq: Annotated[str, "reporting frequency: annual / quarterly"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """Fetch cash flow from local SimFin cache."""
    return f"Local SimFin cash flow for {ticker} ({freq}) on {curr_date}"


def get_simfin_income_statements(
    ticker: Annotated[str, "ticker symbol"],
    freq: Annotated[str, "reporting frequency: annual / quarterly"],
    curr_date: Annotated[str, "current date you are trading at, yyyy-mm-dd"],
) -> str:
    """Fetch income statements from local SimFin cache."""
    return f"Local SimFin income statement for {ticker} ({freq}) on {curr_date}"


def get_reddit_global_news(
    curr_date: Annotated[str, "Current date in yyyy-mm-dd format"],
    look_back_days: Annotated[int, "Number of days to look back"] = 7,
    limit: Annotated[int, "Maximum number of articles to return"] = 5,
) -> str:
    """Fetch global news from local Reddit cache."""
    before = datetime.strptime(curr_date, "%Y-%m-%d") - relativedelta(days=look_back_days)
    return f"Local Reddit global news from {before.strftime('%Y-%m-%d')} to {curr_date} (max {limit} articles)"
