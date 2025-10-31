"""
Browser search tools for stock data retrieval.
Integrates with the browser_search module for web-based data collection.
"""

from typing import Annotated, Optional
import asyncio
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_browser_search_config

try:
    from dataflows.browser_search import search_google, search_stock_news
except ImportError as e:
    print(f"Warning: browser-search module not available: {e}")


def get_browser_google_search(
    query: Annotated[str, "Search query"],
    start_date: Annotated[Optional[str], "Start date in YYYY-MM-DD format"] = None,
    end_date: Annotated[Optional[str], "End date in YYYY-MM-DD format"] = None,
    max_results: Annotated[int, "Maximum number of results"] = 10,
) -> str:
    """
    Retrieve Google search results using browser automation.
    
    Args:
        query: Search query
        start_date: Start date for filtering results
        end_date: End date for filtering results
        max_results: Maximum number of results to retrieve
    
    Returns:
        Search results as formatted string
    """
    try:
        # Get configuration from config.py
        config = get_browser_search_config()
        ollama_host = config.get("ollama_host")
        ollama_model = config.get("ollama_model")
        
        # Run async function
        result = asyncio.run(search_google(
            query=query,
            start_date=start_date,
            end_date=end_date,
            ollama_host=ollama_host,
            ollama_model=ollama_model,
            max_results=max_results
        ))
        
        # Format result
        if result['status'] == 'success':
            return f"# Google Search Results\n\n" \
                   f"Query: {query}\n" \
                   f"Date Range: {start_date} to {end_date}\n" \
                   f"Timestamp: {result['timestamp']}\n\n" \
                   f"Results:\n{result['result']}"
        else:
            return f"Search failed: {result['error']}"
    
    except Exception as e:
        return f"Error retrieving search results: {str(e)}"


def get_browser_stock_news(
    symbol: Annotated[str, "Stock ticker symbol"],
    start_date: Annotated[Optional[str], "Start date in YYYY-MM-DD format"] = None,
    end_date: Annotated[Optional[str], "End date in YYYY-MM-DD format"] = None,
    max_results: Annotated[int, "Maximum number of results"] = 10,
) -> str:
    """
    Retrieve stock-related news using browser automation.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
        start_date: Start date for filtering results
        end_date: End date for filtering results
        max_results: Maximum number of results to retrieve
    
    Returns:
        News results as formatted string
    """
    try:
        # Get configuration from config.py
        config = get_browser_search_config()
        ollama_host = config.get("ollama_host")
        ollama_model = config.get("ollama_model")
        
        # Run async function
        result = asyncio.run(search_stock_news(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            ollama_host=ollama_host,
            ollama_model=ollama_model,
            max_results=max_results
        ))
        
        # Format result
        if result['status'] == 'success':
            return f"# Stock News Results\n\n" \
                   f"Symbol: {symbol}\n" \
                   f"Date Range: {start_date} to {end_date}\n" \
                   f"Timestamp: {result['timestamp']}\n\n" \
                   f"Results:\n{result['result']}"
        else:
            return f"News search failed: {result['error']}"
    
    except Exception as e:
        return f"Error retrieving news: {str(e)}"
