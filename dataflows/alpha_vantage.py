"""
Alpha Vantage vendor implementation for stock data, indicators, fundamentals, and news.
"""

from typing import Annotated
import os
import requests
from datetime import datetime
from dateutil.relativedelta import relativedelta


def get_alpha_vantage_stock(
    symbol: str,
    start_date: str,
    end_date: str
) -> str:
    """Fetch OHLCV data from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "TIME_SERIES_DAILY_ADJUSTED",
            "symbol": symbol,
            "apikey": api_key,
            "outputsize": "full",
            "datatype": "csv"
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        # Filter by date range
        lines = response.text.strip().split('\n')
        result = [lines[0]]  # Header
        
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        for line in lines[1:]:
            date_str = line.split(',')[0]
            try:
                line_dt = datetime.strptime(date_str, "%Y-%m-%d")
                if start_dt <= line_dt <= end_dt:
                    result.append(line)
            except ValueError:
                pass
        
        header = f"# Stock data from Alpha Vantage for {symbol} ({start_date} to {end_date})\n\n"
        return header + '\n'.join(result)
        
    except Exception as e:
        return f"Error fetching Alpha Vantage stock data: {str(e)}"


def get_alpha_vantage_indicator(
    symbol: str,
    indicator: str,
    curr_date: str,
    look_back_days: int,
    interval: str = "daily",
    time_period: int = 14,
    series_type: str = "close"
) -> str:
    """Fetch technical indicators from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        # Supported Alpha Vantage indicators mapping
        indicator_mapping = {
            "close_50_sma": ("SMA", "50"),
            "close_200_sma": ("SMA", "200"),
            "close_10_ema": ("EMA", "10"),
            "macd": ("MACD", None),
            "rsi": ("RSI", str(time_period)),
        }
        
        if indicator not in indicator_mapping:
            return f"Indicator '{indicator}' not supported in Alpha Vantage"
        
        func_name, period = indicator_mapping[indicator]
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": func_name,
            "symbol": symbol,
            "interval": interval,
            "apikey": api_key,
            "datatype": "csv"
        }
        
        if period:
            params["time_period"] = period
        if series_type != "close":
            params["series_type"] = series_type
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        curr_dt = datetime.strptime(curr_date, "%Y-%m-%d")
        before = curr_dt - relativedelta(days=look_back_days)
        
        # Filter data
        lines = response.text.strip().split('\n')
        result_lines = [lines[0]]  # Header
        
        for line in lines[1:]:
            date_str = line.split(',')[0]
            try:
                line_dt = datetime.strptime(date_str, "%Y-%m-%d")
                if before <= line_dt <= curr_dt:
                    result_lines.append(line)
            except ValueError:
                pass
        
        header = f"# {indicator} from Alpha Vantage for {symbol}\n"
        header += f"# Date range: {before.strftime('%Y-%m-%d')} to {curr_date}\n\n"
        
        return header + '\n'.join(result_lines)
        
    except Exception as e:
        return f"Error fetching Alpha Vantage indicator data: {str(e)}"


def get_alpha_vantage_fundamentals(ticker: str, curr_date: str = None) -> str:
    """Fetch company fundamentals from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "OVERVIEW",
            "symbol": ticker,
            "apikey": api_key
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# Company Overview for {ticker}\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching fundamentals: {str(e)}"


def get_alpha_vantage_balance_sheet(ticker: str, freq: str = "quarterly", curr_date: str = None) -> str:
    """Fetch balance sheet from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "BALANCE_SHEET",
            "symbol": ticker,
            "apikey": api_key
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# Balance Sheet for {ticker} ({freq})\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching balance sheet: {str(e)}"


def get_alpha_vantage_cashflow(ticker: str, freq: str = "quarterly", curr_date: str = None) -> str:
    """Fetch cash flow from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "CASH_FLOW",
            "symbol": ticker,
            "apikey": api_key
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# Cash Flow for {ticker} ({freq})\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching cash flow: {str(e)}"


def get_alpha_vantage_income_statement(ticker: str, freq: str = "quarterly", curr_date: str = None) -> str:
    """Fetch income statement from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "INCOME_STATEMENT",
            "symbol": ticker,
            "apikey": api_key
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# Income Statement for {ticker} ({freq})\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching income statement: {str(e)}"


def get_alpha_vantage_news(ticker: str, start_date: str, end_date: str) -> str:
    """Fetch news from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "NEWS_SENTIMENT",
            "tickers": ticker,
            "apikey": api_key,
            "limit": "50"
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# News sentiment for {ticker} ({start_date} to {end_date})\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching news: {str(e)}"


def get_alpha_vantage_insider_transactions(symbol: str) -> str:
    """Fetch insider transactions from Alpha Vantage."""
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "INSIDER_TRANSACTIONS",
            "symbol": symbol,
            "apikey": api_key
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# Insider Transactions for {symbol}\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching insider transactions: {str(e)}"


def get_alpha_vantage_earnings_call_transcript(symbol: str, quarter: str) -> str:
    """
    Fetch earnings call transcript from Alpha Vantage.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'IBM')
        quarter: Fiscal quarter in YYYYQM format (e.g., '2024Q1')
    
    Returns:
        Earnings call transcript data or error message
    """
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return "Error: ALPHA_VANTAGE_API_KEY environment variable not set"
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "EARNINGS_CALL_TRANSCRIPT",
            "symbol": symbol,
            "quarter": quarter,
            "apikey": api_key
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        header = f"# Earnings Call Transcript for {symbol} ({quarter})\n"
        header += f"# Retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + response.text
        
    except Exception as e:
        return f"Error fetching earnings call transcript: {str(e)}"
