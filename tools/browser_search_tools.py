"""
Browser search tools for stock data retrieval.
Integrates with the browser_search module for web-based data collection.
"""

from typing import Annotated, Optional, Dict, Any
import asyncio
import sys
import os
import json
from datetime import datetime

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_browser_search_config

try:
    from dataflows.browser_search import search_google, search_stock_news
except ImportError as e:
    print(f"Warning: browser-search module not available: {e}")


async def get_browser_google_search(
    query: Annotated[str, "Search query"],
    start_date: Annotated[Optional[str], "Start date in YYYY-MM-DD format"] = None,
    end_date: Annotated[Optional[str], "End date in YYYY-MM-DD format"] = None,
    max_results: Annotated[int, "Maximum number of results"] = 10,
) -> Dict[str, Any]:
    """
    Retrieve Google search results using browser automation.
    
    Args:
        query: Search query
        start_date: Start date for filtering results
        end_date: End date for filtering results
        max_results: Maximum number of results to retrieve
    
    Returns:
        Dictionary containing search results and metadata
    """
    try:
        # Get configuration from config.py
        config = get_browser_search_config()
        ollama_host = config.get("ollama_host")
        ollama_model = config.get("ollama_model")
        
        # Call async function
        result = await search_google(
            query=query,
            start_date=start_date,
            end_date=end_date,
            ollama_host=ollama_host,
            ollama_model=ollama_model,
            max_results=max_results
        )
        
        # Return structured result
        if result['status'] == 'success':
            return {
                "status": "success",
                "query": query,
                "start_date": start_date,
                "end_date": end_date,
                "timestamp": result['timestamp'],
                "results": result['result'],
                "model": ollama_model,
                "provider": "google"
            }
        else:
            return {
                "status": "error",
                "query": query,
                "start_date": start_date,
                "end_date": end_date,
                "timestamp": datetime.now().isoformat(),
                "error": result['error'],
                "results": None,
                "model": ollama_model,
                "provider": "google"
            }
    
    except Exception as e:
        return {
            "status": "error",
            "query": query,
            "start_date": start_date,
            "end_date": end_date,
            "timestamp": datetime.now().isoformat(),
            "error": str(e),
            "results": None,
            "model": config.get("ollama_model") if 'config' in locals() else "unknown",
            "provider": "google"
        }


async def get_browser_stock_news(
    symbol: Annotated[str, "Stock ticker symbol"],
    start_date: Annotated[Optional[str], "Start date in YYYY-MM-DD format"] = None,
    end_date: Annotated[Optional[str], "End date in YYYY-MM-DD format"] = None,
    max_results: Annotated[int, "Maximum number of results"] = 10,
) -> Dict[str, Any]:
    """
    Retrieve stock-related news using browser automation.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
        start_date: Start date for filtering results
        end_date: End date for filtering results
        max_results: Maximum number of results to retrieve
    
    Returns:
        Dictionary containing stock news results and metadata
    """
    try:
        # Get configuration from config.py
        config = get_browser_search_config()
        ollama_host = config.get("ollama_host")
        ollama_model = config.get("ollama_model")
        
        # Call async function
        result = await search_stock_news(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            ollama_host=ollama_host,
            ollama_model=ollama_model,
            max_results=max_results
        )
        
        # Return structured result
        if result['status'] == 'success':
            return {
                "status": "success",
                "symbol": symbol,
                "start_date": start_date,
                "end_date": end_date,
                "timestamp": result['timestamp'],
                "results": result['result'],
                "model": ollama_model,
                "provider": "google_news"
            }
        else:
            return {
                "status": "error",
                "symbol": symbol,
                "start_date": start_date,
                "end_date": end_date,
                "timestamp": datetime.now().isoformat(),
                "error": result['error'],
                "results": None,
                "model": ollama_model,
                "provider": "google_news"
            }
    
    except Exception as e:
        return {
            "status": "error",
            "symbol": symbol,
            "start_date": start_date,
            "end_date": end_date,
            "timestamp": datetime.now().isoformat(),
            "error": str(e),
            "results": None,
            "model": config.get("ollama_model") if 'config' in locals() else "unknown",
            "provider": "google_news"
        }
