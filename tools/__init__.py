"""
SenTrading Tools Package
Wraps vendor-specific data fetchers with unified tool interface.
"""

from .core_stock_tools import get_stock_data
from .technical_indicators_tools import get_indicators
from .fundamental_data_tools import (
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement,
)
from .news_data_tools import (
    get_news,
    get_global_news,
    get_insider_sentiment,
    get_insider_transactions,
)

__all__ = [
    # Core stock
    'get_stock_data',
    # Technical indicators
    'get_indicators',
    # Fundamental data
    'get_fundamentals',
    'get_balance_sheet',
    'get_cashflow',
    'get_income_statement',
    # News and sentiment
    'get_news',
    'get_global_news',
    'get_insider_sentiment',
    'get_insider_transactions',
]
