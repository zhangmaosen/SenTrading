"""
YFinance vendor implementation for fetching stock data and indicators.
"""

from typing import Annotated
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
from dateutil.relativedelta import relativedelta


def get_YFin_data_online(
    symbol: Annotated[str, "ticker symbol of the company"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
) -> str:
    """
    Fetch OHLCV stock data from YFinance for a date range.
    """
    try:
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
        
        # Create ticker object
        ticker = yf.Ticker(symbol.upper())
        
        # Fetch historical data for the specified date range
        data = ticker.history(start=start_date, end=end_date)
        
        if data.empty:
            return f"No data found for symbol '{symbol}' between {start_date} and {end_date}"
        
        # Remove timezone info from index for cleaner output
        if data.index.tz is not None:
            data.index = data.index.tz_localize(None)
        
        # Round numerical values to 2 decimal places
        numeric_columns = ["Open", "High", "Low", "Close", "Adj Close"]
        for col in numeric_columns:
            if col in data.columns:
                data[col] = data[col].round(2)
        
        # Convert DataFrame to CSV string
        csv_string = data.to_csv()
        
        # Add header information
        header = f"# Stock data for {symbol.upper()} from {start_date} to {end_date}\n"
        header += f"# Total records: {len(data)}\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + csv_string
        
    except ValueError as e:
        return f"Error: Invalid date format. Use YYYY-MM-DD format. {str(e)}"
    except Exception as e:
        return f"Error retrieving stock data for {symbol}: {str(e)}"


def get_stock_stats_indicators_window(
    symbol: Annotated[str, "ticker symbol of the company"],
    indicator: Annotated[str, "technical indicator to calculate"],
    curr_date: Annotated[str, "The current trading date you are trading on, YYYY-mm-dd"],
    look_back_days: Annotated[int, "how many days to look back"],
) -> str:
    """
    Fetch technical indicators using stockstats library.
    """
    try:
        from stockstats import wrap
        
        curr_date_dt = datetime.strptime(curr_date, "%Y-%m-%d")
        before = curr_date_dt - relativedelta(days=look_back_days)
        
        # Download data with lowercase columns for stockstats
        data = yf.download(
            symbol,
            start=before.strftime("%Y-%m-%d"),
            end=curr_date,
            multi_level_index=False,
            progress=False,
            auto_adjust=False,
        )
        
        if data.empty:
            return f"No data available for {symbol}"
        
        # Lowercase column names for stockstats compatibility
        data.columns = data.columns.str.lower()
        data = data.reset_index()
        
        # Also lowercase the 'Date' column if it exists (from reset_index)
        if 'Date' in data.columns:
            data = data.rename(columns={'Date': 'date'})
        
        # Calculate indicators using stockstats
        df = wrap(data)
        
        # Build output
        indicator_descriptions = {
            "close_50_sma": "50-day Simple Moving Average",
            "close_200_sma": "200-day Simple Moving Average",
            "close_10_ema": "10-day Exponential Moving Average",
            "macd": "MACD (Moving Average Convergence Divergence)",
            "rsi": "RSI (Relative Strength Index)",
            "boll": "Bollinger Bands Middle",
            "atr": "Average True Range",
        }
        
        result_str = f"## Technical Indicator: {indicator}\n\n"
        result_str += f"Date Range: {before.strftime('%Y-%m-%d')} to {curr_date}\n\n"
        
        # Get the indicator values using .get() method for dynamic columns
        try:
            indicator_values = df.get(indicator)
            if indicator_values is None:
                return result_str + f"Error: Indicator '{indicator}' not found in stockstats"
        except Exception as e:
            return result_str + f"Error accessing indicator '{indicator}': {str(e)}"
        
        # Get values for the date range
        # After wrap(), the index is the date
        values = []
        for date_index in indicator_values.index:
            try:
                # Handle different date formats
                if hasattr(date_index, 'to_pydatetime'):
                    date_obj = date_index.to_pydatetime()
                else:
                    date_obj = pd.to_datetime(date_index)
                
                date_obj_naive = date_obj.replace(tzinfo=None) if hasattr(date_obj, 'tzinfo') else date_obj
                
                if before <= date_obj_naive <= curr_date_dt:
                    value = indicator_values[date_index]
                    if pd.notna(value):
                        values.append(f"{date_obj_naive.strftime('%Y-%m-%d')}: {value:.4f}")
            except Exception as e:
                # Skip rows with errors
                continue
        
        if values:
            result_str += "Values:\n" + "\n".join(values)
        else:
            result_str += "No data available for this indicator in the date range"
        
        result_str += f"\n\nDescription: {indicator_descriptions.get(indicator, 'N/A')}"
        return result_str
        
    except Exception as e:
        return f"Error calculating indicator {indicator}: {str(e)}"


def get_balance_sheet(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date (not used for yfinance)"] = None
) -> str:
    """Get balance sheet data from yfinance."""
    try:
        ticker_obj = yf.Ticker(ticker.upper())
        
        if freq.lower() == "quarterly":
            data = ticker_obj.quarterly_balance_sheet
        else:
            data = ticker_obj.balance_sheet
        
        if data.empty:
            return f"No balance sheet data found for symbol '{ticker}'"
        
        csv_string = data.to_csv()
        
        header = f"# Balance Sheet data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + csv_string
        
    except Exception as e:
        return f"Error retrieving balance sheet for {ticker}: {str(e)}"


def get_cashflow(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date (not used for yfinance)"] = None
) -> str:
    """Get cash flow data from yfinance."""
    try:
        ticker_obj = yf.Ticker(ticker.upper())
        
        if freq.lower() == "quarterly":
            data = ticker_obj.quarterly_cashflow
        else:
            data = ticker_obj.cashflow
        
        if data.empty:
            return f"No cash flow data found for symbol '{ticker}'"
        
        csv_string = data.to_csv()
        
        header = f"# Cash Flow data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + csv_string
        
    except Exception as e:
        return f"Error retrieving cash flow for {ticker}: {str(e)}"


def get_income_statement(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date (not used for yfinance)"] = None
) -> str:
    """Get income statement data from yfinance."""
    try:
        ticker_obj = yf.Ticker(ticker.upper())
        
        if freq.lower() == "quarterly":
            data = ticker_obj.quarterly_income_stmt
        else:
            data = ticker_obj.income_stmt
        
        if data.empty:
            return f"No income statement data found for symbol '{ticker}'"
        
        csv_string = data.to_csv()
        
        header = f"# Income Statement data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + csv_string
        
    except Exception as e:
        return f"Error retrieving income statement for {ticker}: {str(e)}"


def get_insider_transactions(
    ticker: Annotated[str, "ticker symbol of the company"]
) -> str:
    """Get insider transactions data from yfinance."""
    try:
        ticker_obj = yf.Ticker(ticker.upper())
        data = ticker_obj.insider_transactions
        
        if data is None or data.empty:
            return f"No insider transactions data found for symbol '{ticker}'"
        
        csv_string = data.to_csv()
        
        header = f"# Insider Transactions data for {ticker.upper()}\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        return header + csv_string
        
    except Exception as e:
        return f"Error retrieving insider transactions for {ticker}: {str(e)}"
