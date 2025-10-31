#!/usr/bin/env python3
"""
Comprehensive test script for all data interfaces defined in TOOLS_CATEGORIES
Tests all tools across core_stock_apis, technical_indicators, fundamental_data, and news_data
"""

import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

from dataflows.interface import route_to_vendor, TOOLS_CATEGORIES

# Set demo API key if not available
if not os.getenv("ALPHA_VANTAGE_API_KEY"):
    os.environ["ALPHA_VANTAGE_API_KEY"] = "demo"

# Create output directory for test results
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_results')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Store test results
test_results = {
    "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    "categories": {}
}

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def print_test(test_num, category, tool_name):
    """Print test info"""
    print(f"\n[Test {test_num}] {category} -> {tool_name}")
    print("-" * 80)

def save_test_data(category, tool_name, result, params):
    """Save test data to file and track in results"""
    try:
        # Create category directory if it doesn't exist
        category_dir = os.path.join(OUTPUT_DIR, category)
        os.makedirs(category_dir, exist_ok=True)
        
        # Generate filename
        filename = f"{tool_name}_result.txt"
        filepath = os.path.join(category_dir, filename)
        
        # Save data to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Tool: {tool_name}\n")
            f.write(f"Category: {category}\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Parameters: {params}\n")
            f.write("=" * 80 + "\n\n")
            f.write(result)
        
        # Track in results
        if category not in test_results["categories"]:
            test_results["categories"][category] = {}
        
        test_results["categories"][category][tool_name] = {
            "status": "success",
            "file": filepath,
            "size": len(result),
            "params": params
        }
        
        print(f"✓ Data saved to: {filepath}")
        return True
    except Exception as e:
        print(f"✗ Failed to save data: {e}")
        if category not in test_results["categories"]:
            test_results["categories"][category] = {}
        test_results["categories"][category][tool_name] = {
            "status": "error",
            "error": str(e)
        }
        return False

def test_core_stock_apis():
    """Test core_stock_apis category"""
    print_header("TESTING: core_stock_apis")
    
    test_num = 1
    category = "core_stock_apis"
    
    # Test: get_stock_data
    tool_name = "get_stock_data"
    print_test(test_num, category, tool_name)
    try:
        symbol = "IBM"
        start_date = "2024-01-01"
        end_date = "2024-01-31"
        params = f"symbol={symbol}, start_date={start_date}, end_date={end_date}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, symbol, start_date, end_date)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")

def test_technical_indicators():
    """Test technical_indicators category"""
    print_header("TESTING: technical_indicators")
    
    test_num = 1
    category = "technical_indicators"
    
    # Test: get_indicators
    tool_name = "get_indicators"
    print_test(test_num, category, tool_name)
    try:
        symbol = "IBM"
        indicator = "close_50_sma"
        curr_date = "2024-01-31"
        look_back_days = 100  # Increased from 30 to 100 to get enough data for 50-day SMA
        params = f"symbol={symbol}, indicator={indicator}, curr_date={curr_date}, look_back_days={look_back_days}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, symbol, indicator, curr_date, look_back_days)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")

def test_fundamental_data():
    """Test fundamental_data category"""
    print_header("TESTING: fundamental_data")
    
    category = "fundamental_data"
    test_num = 1
    
    # Test 1: get_fundamentals
    tool_name = "get_fundamentals"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        params = f"ticker={ticker}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 2: get_balance_sheet
    tool_name = "get_balance_sheet"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        freq = "quarterly"
        params = f"ticker={ticker}, freq={freq}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker, freq)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 3: get_cashflow
    tool_name = "get_cashflow"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        freq = "quarterly"
        params = f"ticker={ticker}, freq={freq}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker, freq)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 4: get_income_statement
    tool_name = "get_income_statement"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        freq = "quarterly"
        params = f"ticker={ticker}, freq={freq}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker, freq)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")

def test_news_data():
    """Test news_data category"""
    print_header("TESTING: news_data")
    
    category = "news_data"
    test_num = 1
    
    # Test 1: get_news
    tool_name = "get_news"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        start_date = "2024-01-01"
        end_date = "2024-01-31"
        params = f"ticker={ticker}, start_date={start_date}, end_date={end_date}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker, start_date, end_date)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 2: get_global_news
    tool_name = "get_global_news"
    print_test(test_num, category, tool_name)
    try:
        curr_date = "2024-01-31"
        look_back_days = 7
        limit = 5
        params = f"curr_date={curr_date}, look_back_days={look_back_days}, limit={limit}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, curr_date, look_back_days, limit)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 3: get_insider_sentiment
    tool_name = "get_insider_sentiment"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        curr_date = "2024-01-31"
        params = f"ticker={ticker}, curr_date={curr_date}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker, curr_date)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 4: get_insider_transactions
    tool_name = "get_insider_transactions"
    print_test(test_num, category, tool_name)
    try:
        ticker = "IBM"
        params = f"ticker={ticker}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, ticker)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")
    
    test_num += 1
    
    # Test 5: get_earnings_call_transcript
    tool_name = "get_earnings_call_transcript"
    print_test(test_num, category, tool_name)
    try:
        symbol = "IBM"
        quarter = "2024Q1"
        params = f"symbol={symbol}, quarter={quarter}"
        print(f"Parameters: {params}")
        
        result = route_to_vendor(tool_name, symbol, quarter)
        
        if result:
            print(f"✓ SUCCESS - Retrieved {len(result)} characters")
            save_test_data(category, tool_name, result, params)
            print(f"Preview:\n{result[:300]}...\n")
        else:
            print("✗ FAILED - No result returned")
    except Exception as e:
        print(f"✗ FAILED - Exception: {e}")

def print_summary():
    """Print test summary"""
    print_header("TEST SUMMARY")
    
    print("\nTools Categories Overview:")
    for category, info in TOOLS_CATEGORIES.items():
        tools_list = ", ".join(info["tools"])
        print(f"\n  {category}:")
        print(f"    Description: {info['description']}")
        print(f"    Tools: {tools_list}")

def main():
    """Run all tests"""
    print_summary()
    
    print_header("RUNNING INTERFACE TESTS")
    
    # Run tests for each category
    test_core_stock_apis()
    test_technical_indicators()
    test_fundamental_data()
    test_news_data()
    
    print_header("SAVING TEST RESULTS SUMMARY")
    
    # Save results summary
    summary_file = os.path.join(OUTPUT_DIR, 'test_summary.json')
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(test_results, f, indent=2, ensure_ascii=False)
    print(f"✓ Test summary saved to: {summary_file}")
    
    print_header("ALL TESTS COMPLETED")
    print(f"\nTest results saved to: {OUTPUT_DIR}")
    print("\nNote: Some tests may fail due to:")
    print("  - Invalid API keys (demo key has limitations)")
    print("  - Network connectivity issues")
    print("  - Vendor service unavailability")
    print("  - Missing local data sources")
    print("\nFor production use, ensure proper API keys are configured.")

if __name__ == "__main__":
    main()
