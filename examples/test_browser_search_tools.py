#!/usr/bin/env python3
"""
Test script for browser search tools.
Tests the functionality of browser-based search capabilities.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_browser_search_config, validate_config
import asyncio


def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def test_config():
    """Test configuration loading"""
    print_header("Test 1: Configuration Loading")
    
    try:
        config = get_browser_search_config()
        
        print("\n✓ Browser Search Configuration:")
        for key, value in config.items():
            if "api" in key.lower() or "key" in key.lower() or "password" in key.lower():
                print(f"  {key}: ***")
            else:
                print(f"  {key}: {value}")
        
        print("\n✓ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"\n✗ Failed to load configuration: {e}")
        return False


def test_import_browser_search():
    """Test importing browser search module"""
    print_header("Test 2: Import Browser Search Module")
    
    try:
        from dataflows.browser_search import BrowserSearchAgent, search_google, search_stock_news
        print("\n✓ Successfully imported:")
        print("  - BrowserSearchAgent")
        print("  - search_google")
        print("  - search_stock_news")
        return True
    except ImportError as e:
        print(f"\n✗ Failed to import browser search module: {e}")
        print("\nNote: This is expected if browser-use is not installed.")
        print("Install with: pip install browser-use")
        return False


def test_import_tools():
    """Test importing browser search tools"""
    print_header("Test 3: Import Browser Search Tools")
    
    try:
        from tools.browser_search_tools import get_browser_google_search, get_browser_stock_news
        print("\n✓ Successfully imported tools:")
        print("  - get_browser_google_search")
        print("  - get_browser_stock_news")
        return True
    except ImportError as e:
        print(f"\n✗ Failed to import tools: {e}")
        return False


async def test_agent_initialization():
    """Test BrowserSearchAgent initialization"""
    print_header("Test 4: BrowserSearchAgent Initialization")
    
    try:
        from dataflows.browser_search import BrowserSearchAgent
        config = get_browser_search_config()
        
        agent = BrowserSearchAgent(
            ollama_host=config.get("ollama_host"),
            ollama_model=config.get("ollama_model"),
            timeout=30
        )
        
        print(f"\n✓ BrowserSearchAgent initialized:")
        print(f"  Ollama Host: {agent.ollama_host}")
        print(f"  Ollama Model: {agent.ollama_model}")
        print(f"  Timeout: {agent.timeout}s")
        print(f"  LLM: {agent.llm}")
        
        return True
    except Exception as e:
        print(f"\n✗ Failed to initialize agent: {e}")
        return False


def test_validate_config():
    """Test configuration validation"""
    print_header("Test 5: Configuration Validation")
    
    is_valid = validate_config()
    
    if is_valid:
        print("\n✓ Configuration validation passed")
    else:
        print("\n⚠ Configuration validation found issues (see above)")
    
    return is_valid


def print_summary(results):
    """Print test summary"""
    print_header("TEST SUMMARY")
    
    tests = [
        "Configuration Loading",
        "Import Browser Search Module",
        "Import Browser Search Tools",
        "BrowserSearchAgent Initialization",
        "Configuration Validation"
    ]
    
    print("\nTest Results:")
    for i, (test_name, passed) in enumerate(zip(tests, results), 1):
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {i}. {test_name}: {status}")
    
    passed_count = sum(results)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n✓ All tests passed!")
    else:
        print(f"\n⚠ {total_count - passed_count} test(s) failed")
    
    print("\n" + "=" * 80 + "\n")


def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("  Browser Search Tools Test Suite")
    print("=" * 80)
    
    results = []
    
    # Test 1: Configuration
    results.append(test_config())
    
    # Test 2: Import browser search module
    results.append(test_import_browser_search())
    
    # Test 3: Import tools
    results.append(test_import_tools())
    
    # Test 4: Agent initialization (only if browser_search can be imported)
    if results[1]:
        try:
            results.append(asyncio.run(test_agent_initialization()))
        except Exception as e:
            print(f"Skipped agent initialization test: {e}")
            results.append(False)
    else:
        print("\nSkipping BrowserSearchAgent initialization test (module not available)")
        results.append(False)
    
    # Test 5: Validate config
    results.append(test_validate_config())
    
    # Print summary
    print_summary(results)
    
    # Return exit code
    return 0 if all(results) else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
