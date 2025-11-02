"""
Configuration management for data flows.
Based on TradingAgents' design pattern.
Imports from root config.py for centralized configuration.
"""
import os
import sys
from typing import Dict, Optional

# Add parent directory to path to import root config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config import Config, get_config as root_get_config
    USE_ROOT_CONFIG = True
except ImportError:
    USE_ROOT_CONFIG = False

# Default configuration fallback
DEFAULT_CONFIG = {
    "data_vendors": {
        "core_stock_apis": "yfinance",       # Options: yfinance, alpha_vantage, local
        "technical_indicators": "yfinance",  # Options: yfinance, alpha_vantage, local
        "fundamental_data": "alpha_vantage", # Options: openai, alpha_vantage, local
        "news_data": "alpha_vantage",        # Options: openai, alpha_vantage, google, local
    },
    "tool_vendors": {
        # Tool-level overrides (takes precedence over category-level)
        # Example: "get_stock_data": "yfinance",
    },
    "data_cache_dir": "data/cache",
    "data_dir": "data",
}

# Use default config but allow it to be overridden
_config: Optional[Dict] = None


def initialize_config(custom_config: Dict = None):
    """Initialize the configuration with default values."""
    global _config
    if _config is None:
        if USE_ROOT_CONFIG:
            _config = root_get_config()
        else:
            _config = DEFAULT_CONFIG.copy()
        if custom_config:
            _config.update(custom_config)


def set_config(custom_config: Dict):
    """Update the configuration with custom values."""
    global _config
    if _config is None:
        if USE_ROOT_CONFIG:
            _config = root_get_config()
        else:
            _config = DEFAULT_CONFIG.copy()
    _config.update(custom_config)


def get_config() -> Dict:
    """Get the current configuration."""
    if _config is None:
        initialize_config()
    return _config.copy()



# Initialize with default config
initialize_config()
