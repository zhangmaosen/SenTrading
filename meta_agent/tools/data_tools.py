"""
Data Tools for Investment Agents - LangGraph Integration
基于 dataflows/ 的数据接口，为 Agent 提供 Tool Calling 能力
"""

import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dataflows.interface import route_to_vendor
from langchain_core.tools import tool


# ========================================
# Core Stock Data Tools
# ========================================

@tool
def get_stock_data_tool(
    symbol: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> str:
    """
    获取股票的 OHLCV 价格数据
    
    Args:
        symbol: 股票代码，如 'AAPL', 'TSLA'
        start_date: 开始日期，格式 'YYYY-MM-DD'，默认为 30 天前
        end_date: 结束日期，格式 'YYYY-MM-DD'，默认为今天
    
    Returns:
        包含价格数据的字符串
    """
    try:
        # 设置默认日期
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        # yfinance 使用 symbol 参数
        result = route_to_vendor(
            "get_stock_data",
            symbol=symbol,
            start_date=start_date,
            end_date=end_date
        )
        
        return str(result)
    except Exception as e:
        return f"获取股票数据失败: {str(e)}"


@tool
def get_technical_indicators_tool(
    symbol: str,
    indicator: str = "rsi_30",
    window: int = 30
) -> str:
    """
    获取技术指标数据
    
    Args:
        symbol: 股票代码
        indicator: 技术指标，如 'rsi_30', 'macd', 'boll' 等
        window: 回看天数
    
    Returns:
        包含技术指标的字符串
    """
    try:
        # 设置当前日期
        curr_date = datetime.now().strftime('%Y-%m-%d')
        
        # yfinance 使用 symbol, indicator, curr_date, look_back_days
        result = route_to_vendor(
            "get_indicators",
            symbol=symbol,
            indicator=indicator,
            curr_date=curr_date,
            look_back_days=window
        )
        
        return str(result)
    except Exception as e:
        return f"获取技术指标失败: {str(e)}"


# ========================================
# Fundamental Data Tools
# ========================================

@tool
def get_fundamentals_tool(symbol: str) -> str:
    """
    获取公司基本面数据
    
    Args:
        symbol: 股票代码
    
    Returns:
        包含基本面指标的 JSON 字符串，如 PE, ROE, 市值等
    """
    try:
        # dataflows 使用 ticker 参数
        result = route_to_vendor("get_fundamentals", ticker=symbol)
        return str(result)
    except Exception as e:
        return f"获取基本面数据失败: {str(e)}"


@tool
def get_balance_sheet_tool(symbol: str, period: str = "quarterly") -> str:
    """
    获取资产负债表
    
    Args:
        symbol: 股票代码
        period: 报告周期，'annual' (年度) 或 'quarterly' (季度)
    
    Returns:
        资产负债表数据的字符串
    """
    try:
        # yfinance 使用 ticker, freq
        result = route_to_vendor(
            "get_balance_sheet",
            ticker=symbol,
            freq=period
        )
        return str(result)
    except Exception as e:
        return f"获取资产负债表失败: {str(e)}"


@tool
def get_cashflow_tool(symbol: str, period: str = "quarterly") -> str:
    """
    获取现金流量表
    
    Args:
        symbol: 股票代码
        period: 报告周期，'annual' (年度) 或 'quarterly' (季度)
    
    Returns:
        现金流量表数据的字符串
    """
    try:
        # yfinance 使用 ticker, freq
        result = route_to_vendor(
            "get_cashflow",
            ticker=symbol,
            freq=period
        )
        return str(result)
    except Exception as e:
        return f"获取现金流量表失败: {str(e)}"


@tool
def get_income_statement_tool(symbol: str, period: str = "quarterly") -> str:
    """
    获取利润表
    
    Args:
        symbol: 股票代码
        period: 报告周期，'annual' (年度) 或 'quarterly' (季度)
    
    Returns:
        利润表数据的字符串
    """
    try:
        # yfinance 使用 ticker, freq
        result = route_to_vendor(
            "get_income_statement",
            ticker=symbol,
            freq=period
        )
        return str(result)
    except Exception as e:
        return f"获取利润表失败: {str(e)}"


# ========================================
# News & Sentiment Tools
# ========================================

@tool
def get_news_tool(symbol: str, days_back: int = 7) -> str:
    """
    获取公司相关新闻
    
    Args:
        symbol: 股票代码
        days_back: 回看天数，默认7天
    
    Returns:
        新闻列表的字符串
    """
    try:
        # 计算日期范围
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        # google news 使用 query, start_date, end_date
        result = route_to_vendor(
            "get_news",
            query=symbol,
            start_date=start_date,
            end_date=end_date
        )
        return str(result)
    except Exception as e:
        return f"获取新闻失败: {str(e)}"


@tool
def get_insider_transactions_tool(symbol: str) -> str:
    """
    获取内部人交易数据
    
    Args:
        symbol: 股票代码
    
    Returns:
        内部人交易记录的字符串
    """
    try:
        # yfinance 使用 ticker
        result = route_to_vendor(
            "get_insider_transactions",
            ticker=symbol
        )
        return str(result)
    except Exception as e:
        return f"获取内部人交易失败: {str(e)}"


# ========================================
# Tool Collections
# ========================================

# 所有工具的列表
ALL_TOOLS = [
    get_stock_data_tool,
    get_technical_indicators_tool,
    get_fundamentals_tool,
    get_balance_sheet_tool,
    get_cashflow_tool,
    get_income_statement_tool,
    get_news_tool,
    get_insider_transactions_tool,
]

# 工具名称到工具的映射（用于动态调用）
TOOL_DICT = {tool.name: tool for tool in ALL_TOOLS}


# ========================================
# Tool Category Mapping
# ========================================

TOOL_CATEGORIES = {
    "price_data": [get_stock_data_tool, get_technical_indicators_tool],
    "fundamental": [
        get_fundamentals_tool,
        get_balance_sheet_tool,
        get_cashflow_tool,
        get_income_statement_tool
    ],
    "news_sentiment": [get_news_tool, get_insider_transactions_tool],
}


def get_tools_by_category(category: str) -> List:
    """
    根据类别获取工具列表
    
    Args:
        category: 工具类别，如 'price_data', 'fundamental', 'news_sentiment'
    
    Returns:
        工具列表
    """
    return TOOL_CATEGORIES.get(category, [])
