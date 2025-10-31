"""
Central configuration management for SenTrading project.
Manages all vendor APIs, LLM settings, tool configurations, and service settings.
This is the single source of truth for all project configuration.
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Central configuration class for the project"""
    
    # ========================================================================
    # API Keys and credentials
    # ========================================================================
    ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")
    FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    
    # ========================================================================
    # Browser automation and LLM settings
    # ========================================================================
    BROWSER_USE_ENABLE = os.getenv("BROWSER_USE_ENABLE", "false").lower() == "true"
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2:latest")
    
    # Browser search configuration
    BROWSER_SEARCH_CONFIG = {
        "ollama_host": OLLAMA_HOST,
        "ollama_model": OLLAMA_MODEL,
        "browser_use_enable": BROWSER_USE_ENABLE,
        "browser_timeout": 30,
        "max_retries": 3,
        "timeout": 30,
        "headless": True,
        "width": 1280,
        "height": 720,
    }
    
    # ========================================================================
    # Searxng configuration
    # ========================================================================
    SEARXNG_BASE_URL = os.getenv("SEARXNG_BASE_URL", "http://localhost:8888")
    
    SEARXNG_CATEGORIES = {
        "general": "通用搜索",
        "news": "新闻搜索",
        "images": "图片搜索",
        "videos": "视频搜索",
        "social_media": "社交媒体",
        "it": "IT/科技",
        "science": "科学",
        "music": "音乐",
        "map": "地图",
    }
    
    SEARXNG_LANGUAGES = {
        "all": "所有语言",
        "zh": "中文",
        "en": "英文",
        "es": "西班牙语",
        "fr": "法语",
        "de": "德语",
        "it": "意大利语",
        "ja": "日语",
        "ko": "韩语",
        "ru": "俄语",
        "pt": "葡萄牙语",
        "ar": "阿拉伯语",
    }
    
    SEARXNG_TIME_RANGES = {
        "": "任何时间",
        "day": "过去24小时",
        "week": "过去7天",
        "month": "过去1个月",
        "year": "过去1年",
    }
    
    SEARXNG_DEFAULT_PARAMS = {
        "safesearch": 0,  # 0=off, 1=moderate, 2=strict
        "format": "json",  # json 或 xml
        "pageno": 1,  # 页码 (1-based)
    }
    
    SEARXNG_REQUEST_CONFIG = {
        "timeout": 10,
        "max_retries": 3,
        "verify_ssl": False,
        "connect_timeout": 5,
        "read_timeout": 10,
    }
    
    # ========================================================================
    # Data vendor configuration
    # ========================================================================
    DATA_VENDORS = {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    }
    
    # Tool-level vendor configuration (overrides category level)
    TOOL_VENDORS = {}
    
    # ========================================================================
    # Logging configuration
    # ========================================================================
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/sentrading.log")
    
    # ========================================================================
    # Data storage configuration
    # ========================================================================
    DATA_CACHE_DIR = os.getenv("DATA_CACHE_DIR", "data/cache")
    DATA_DIR = os.getenv("DATA_DIR", "data")


# ============================================================================
# Configuration retrieval functions
# ============================================================================

def get_config() -> Dict[str, Any]:
    """
    Get the full configuration dictionary for dataflows.
    
    Returns:
        Dictionary containing data_vendors and tool_vendors configuration
    """
    return {
        "data_vendors": Config.DATA_VENDORS,
        "tool_vendors": Config.TOOL_VENDORS,
    }


def get_browser_search_config() -> Dict[str, Any]:
    """
    Get browser search configuration.
    
    Returns:
        Dictionary containing browser search settings
    """
    return Config.BROWSER_SEARCH_CONFIG.copy()


def get_searxng_config() -> Dict[str, Any]:
    """
    Get Searxng service configuration.
    
    Returns:
        Dictionary containing Searxng settings
    """
    return {
        "base_url": Config.SEARXNG_BASE_URL,
        "categories": Config.SEARXNG_CATEGORIES,
        "languages": Config.SEARXNG_LANGUAGES,
        "time_ranges": Config.SEARXNG_TIME_RANGES,
        "default_params": Config.SEARXNG_DEFAULT_PARAMS,
        "request_config": Config.SEARXNG_REQUEST_CONFIG,
    }


def get_api_keys() -> Dict[str, str]:
    """
    Get all configured API keys.
    
    Returns:
        Dictionary containing API keys for various services
    """
    return {
        "alpha_vantage": Config.ALPHA_VANTAGE_API_KEY,
        "finnhub": Config.FINNHUB_API_KEY,
        "groq": Config.GROQ_API_KEY,
        "openai": Config.OPENAI_API_KEY,
    }


def get_ollama_config() -> Dict[str, Any]:
    """
    Get Ollama LLM configuration.
    
    Returns:
        Dictionary containing Ollama settings
    """
    return {
        "host": Config.OLLAMA_HOST,
        "model": Config.OLLAMA_MODEL,
        "enabled": Config.BROWSER_USE_ENABLE,
    }


# ============================================================================
# Validation functions
# ============================================================================

def validate_config() -> bool:
    """
    Validate critical configuration settings.
    
    Returns:
        True if configuration is valid, False otherwise
    """
    issues = []
    
    # Check API keys
    if not Config.ALPHA_VANTAGE_API_KEY or Config.ALPHA_VANTAGE_API_KEY == "demo":
        issues.append("Warning: Using demo ALPHA_VANTAGE_API_KEY")
    
    if Config.BROWSER_USE_ENABLE and not Config.OLLAMA_HOST:
        issues.append("Error: OLLAMA_HOST not configured but BROWSER_USE_ENABLE is True")
    
    if Config.BROWSER_USE_ENABLE and not Config.OLLAMA_MODEL:
        issues.append("Error: OLLAMA_MODEL not configured but BROWSER_USE_ENABLE is True")
    
    # Print issues
    for issue in issues:
        print(issue)
    
    return len([i for i in issues if i.startswith("Error")]) == 0


def print_config_summary():
    """Print a summary of the current configuration"""
    print("\n" + "=" * 70)
    print("SenTrading Configuration Summary")
    print("=" * 70)
    
    print("\n📊 Data Vendors:")
    for category, vendor in Config.DATA_VENDORS.items():
        print(f"  {category}: {vendor}")
    
    print("\n🤖 LLM & Browser Settings:")
    print(f"  Ollama Host: {Config.OLLAMA_HOST}")
    print(f"  Ollama Model: {Config.OLLAMA_MODEL}")
    print(f"  Browser Use Enabled: {Config.BROWSER_USE_ENABLE}")
    
    print("\n🔍 Searxng Settings:")
    print(f"  Base URL: {Config.SEARXNG_BASE_URL}")
    print(f"  Categories: {len(Config.SEARXNG_CATEGORIES)}")
    print(f"  Languages: {len(Config.SEARXNG_LANGUAGES)}")
    
    print("\n🔑 API Keys Status:")
    print(f"  Alpha Vantage: {'✓ Set' if Config.ALPHA_VANTAGE_API_KEY != 'demo' else '✗ Demo'}")
    print(f"  Finnhub: {'✓ Set' if Config.FINNHUB_API_KEY else '✗ Not Set'}")
    print(f"  Groq: {'✓ Set' if Config.GROQ_API_KEY else '✗ Not Set'}")
    print(f"  OpenAI: {'✓ Set' if Config.OPENAI_API_KEY else '✗ Not Set'}")
    
    print("\n📝 Logging & Storage:")
    print(f"  Log Level: {Config.LOG_LEVEL}")
    print(f"  Log File: {Config.LOG_FILE}")
    print(f"  Data Directory: {Config.DATA_DIR}")
    print(f"  Cache Directory: {Config.DATA_CACHE_DIR}")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    print_config_summary()
    if validate_config():
        print("✓ Configuration is valid")
    else:
        print("✗ Configuration has issues")


import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Central configuration class for the project"""
    
    # API Keys and credentials
    ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")
    FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    
    # Browser automation and LLM settings
    BROWSER_USE_ENABLE = os.getenv("BROWSER_USE_ENABLE", "false").lower() == "true"
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
    
    # Data vendor configuration
    DATA_VENDORS = {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    }
    
    # Tool-level vendor configuration (overrides category level)
    TOOL_VENDORS = {}
    
    # Browser search configuration
    BROWSER_SEARCH_CONFIG = {
        "ollama_host": OLLAMA_HOST,
        "ollama_model": OLLAMA_MODEL,
        "browser_use_enable": BROWSER_USE_ENABLE,
        "timeout": 30,
        "headless": True,
    }
    
    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/sentrading.log")


def get_config() -> Dict[str, Any]:
    """
    Get the full configuration dictionary for dataflows.
    
    Returns:
        Dictionary containing data_vendors and tool_vendors configuration
    """
    return {
        "data_vendors": Config.DATA_VENDORS,
        "tool_vendors": Config.TOOL_VENDORS,
    }


def get_browser_search_config() -> Dict[str, Any]:
    """
    Get browser search configuration.
    
    Returns:
        Dictionary containing browser search settings
    """
    return Config.BROWSER_SEARCH_CONFIG


def get_api_keys() -> Dict[str, str]:
    """
    Get all configured API keys.
    
    Returns:
        Dictionary containing API keys for various services
    """
    return {
        "alpha_vantage": Config.ALPHA_VANTAGE_API_KEY,
        "finnhub": Config.FINNHUB_API_KEY,
        "groq": Config.GROQ_API_KEY,
        "openai": Config.OPENAI_API_KEY,
    }


def get_ollama_config() -> Dict[str, Any]:
    """
    Get Ollama LLM configuration.
    
    Returns:
        Dictionary containing Ollama settings
    """
    return {
        "host": Config.OLLAMA_HOST,
        "model": Config.OLLAMA_MODEL,
        "enabled": Config.BROWSER_USE_ENABLE,
    }


def validate_config() -> bool:
    """
    Validate critical configuration settings.
    
    Returns:
        True if configuration is valid, False otherwise
    """
    issues = []
    
    # Check API keys
    if not Config.ALPHA_VANTAGE_API_KEY or Config.ALPHA_VANTAGE_API_KEY == "demo":
        issues.append("Warning: Using demo ALPHA_VANTAGE_API_KEY")
    
    if Config.BROWSER_USE_ENABLE and not Config.OLLAMA_HOST:
        issues.append("Error: OLLAMA_HOST not configured but BROWSER_USE_ENABLE is True")
    
    if Config.BROWSER_USE_ENABLE and not Config.OLLAMA_MODEL:
        issues.append("Error: OLLAMA_MODEL not configured but BROWSER_USE_ENABLE is True")
    
    # Print issues
    for issue in issues:
        print(issue)
    
    return len([i for i in issues if i.startswith("Error")]) == 0


def print_config_summary():
    """Print a summary of the current configuration"""
    print("\n" + "=" * 60)
    print("SenTrading Configuration Summary")
    print("=" * 60)
    
    print("\n📊 Data Vendors:")
    for category, vendor in Config.DATA_VENDORS.items():
        print(f"  {category}: {vendor}")
    
    print("\n🤖 LLM Settings:")
    print(f"  Ollama Host: {Config.OLLAMA_HOST}")
    print(f"  Ollama Model: {Config.OLLAMA_MODEL}")
    print(f"  Browser Use Enabled: {Config.BROWSER_USE_ENABLE}")
    
    print("\n🔑 API Keys Status:")
    print(f"  Alpha Vantage: {'✓ Set' if Config.ALPHA_VANTAGE_API_KEY != 'demo' else '✗ Demo'}")
    print(f"  Finnhub: {'✓ Set' if Config.FINNHUB_API_KEY else '✗ Not Set'}")
    print(f"  Groq: {'✓ Set' if Config.GROQ_API_KEY else '✗ Not Set'}")
    print(f"  OpenAI: {'✓ Set' if Config.OPENAI_API_KEY else '✗ Not Set'}")
    
    print("\n📝 Logging:")
    print(f"  Log Level: {Config.LOG_LEVEL}")
    print(f"  Log File: {Config.LOG_FILE}")
    
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    print_config_summary()
    if validate_config():
        print("✓ Configuration is valid")
    else:
        print("✗ Configuration has issues")
