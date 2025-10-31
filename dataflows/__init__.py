"""
SenTrading Data Flows - Multi-vendor data aggregation framework
Based on TradingAgents architecture
"""

from .config import get_config, set_config, initialize_config
from .interface import route_to_vendor, get_category_for_method, get_vendor, TOOLS_CATEGORIES

__all__ = [
    'route_to_vendor',
    'get_category_for_method',
    'get_vendor',
    'get_config',
    'set_config',
    'initialize_config',
    'TOOLS_CATEGORIES',
]
