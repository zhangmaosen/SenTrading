#!/usr/bin/env python3
"""
Example usage of browser search functionality
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataflows.browser_search import (
    BrowserSearchAgent, 
    search_google,
    search_stock_news
)
from dotenv import load_dotenv


async def example_basic_search():
    """Example 1: Basic Google search"""
    print("\n" + "=" * 80)
    print("Example 1: Basic Google Search")
    print("=" * 80)
    
    result = await search_google(
        query="Python web scraping",
        ollama_host=os.getenv("OLLAMA_HOST", "localhost:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen2:latest"),
        max_results=5
    )
    
    print(f"Status: {result['status']}")
    print(f"Task: {result['task']}")
    if result['error']:
        print(f"Error: {result['error']}")
    else:
        print(f"Result Summary: First 500 chars of result")
        print(str(result['result'])[:500])


async def example_date_filtered_search():
    """Example 2: Google search with date range"""
    print("\n" + "=" * 80)
    print("Example 2: Google Search with Date Range")
    print("=" * 80)
    
    result = await search_google(
        query="TSLA stock",
        start_date="2024-06-01",
        end_date="2024-06-30",
        ollama_host=os.getenv("OLLAMA_HOST", "localhost:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen2:latest"),
        max_results=5
    )
    
    print(f"Status: {result['status']}")
    print(f"Task: {result['task']}")
    if result['error']:
        print(f"Error: {result['error']}")
    else:
        print(f"Result Summary: First 500 chars of result")
        print(str(result['result'])[:500])


async def example_stock_news():
    """Example 3: Stock news search"""
    print("\n" + "=" * 80)
    print("Example 3: Stock News Search")
    print("=" * 80)
    
    result = await search_stock_news(
        symbol="AAPL",
        start_date="2024-01-01",
        end_date="2024-01-31",
        ollama_host=os.getenv("OLLAMA_HOST", "localhost:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen2:latest"),
        max_results=5
    )
    
    print(f"Status: {result['status']}")
    print(f"Task: {result['task']}")
    if result['error']:
        print(f"Error: {result['error']}")
    else:
        print(f"Result Summary: First 500 chars of result")
        print(str(result['result'])[:500])


async def example_custom_agent():
    """Example 4: Using BrowserSearchAgent directly"""
    print("\n" + "=" * 80)
    print("Example 4: Custom BrowserSearchAgent")
    print("=" * 80)
    
    try:
        agent = BrowserSearchAgent(
            ollama_host=os.getenv("OLLAMA_HOST", "localhost:11434"),
            ollama_model=os.getenv("OLLAMA_MODEL", "qwen2:latest")
        )
        
        result = await agent.search_google(
            query="machine learning",
            max_results=3
        )
        
        print(f"Status: {result['status']}")
        if result['error']:
            print(f"Error: {result['error']}")
        else:
            print(f"Result Summary: First 500 chars of result")
            print(str(result['result'])[:500])
    
    except Exception as e:
        print(f"Error creating agent: {e}")


async def main():
    """Run all examples"""
    load_dotenv()
    
    print("\n" + "=" * 80)
    print("Browser Search Examples")
    print("=" * 80)
    print("Note: These examples require:")
    print("  1. browser-use package installed")
    print("  2. Ollama running at specified host")
    print("  3. Selected model available in Ollama")
    
    try:
        # Run examples
        await example_basic_search()
        await example_date_filtered_search()
        await example_stock_news()
        await example_custom_agent()
        
    except ImportError as e:
        print(f"\nError: browser-use package not installed")
        print(f"Install with: pip install browser-use")
        print(f"Details: {e}")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("Examples completed")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
