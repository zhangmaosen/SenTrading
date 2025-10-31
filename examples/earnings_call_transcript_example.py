#!/usr/bin/env python3
"""
Example usage of the earnings call transcript functionality
This demonstrates how to use the new get_earnings_call_transcript tool
"""

import os
from tools.news_data_tools import get_earnings_call_transcript

def main():
    """Main example function"""
    
    # Ensure API key is available
    if not os.getenv("ALPHA_VANTAGE_API_KEY"):
        print("Note: Using demo API key. For real data, set ALPHA_VANTAGE_API_KEY environment variable")
        os.environ["ALPHA_VANTAGE_API_KEY"] = "demo"
    
    print("=" * 70)
    print("Earnings Call Transcript Example")
    print("=" * 70)
    
    # Example 1: IBM Q1 2024
    print("\n1. Fetching IBM Q1 2024 earnings call transcript:")
    print("-" * 70)
    result = get_earnings_call_transcript("IBM", "2024Q1")
    print(result[:1000])  # Print first 1000 characters
    print("\n... (output truncated)\n")
    
    # Example 2: Apple Q2 2024
    print("2. Fetching Apple Q2 2024 earnings call transcript:")
    print("-" * 70)
    result = get_earnings_call_transcript("AAPL", "2024Q2")
    print(result[:1000])  # Print first 1000 characters
    print("\n... (output truncated)\n")
    
    # Example 3: Microsoft Q3 2024
    print("3. Fetching Microsoft Q3 2024 earnings call transcript:")
    print("-" * 70)
    result = get_earnings_call_transcript("MSFT", "2024Q3")
    print(result[:1000])  # Print first 1000 characters
    print("\n... (output truncated)\n")
    
    print("=" * 70)
    print("Examples completed!")
    print("=" * 70)

if __name__ == "__main__":
    main()
