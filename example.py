"""
SenTrading 使用示例
展示多数据源聚合框架的核心功能
"""

from dataflows import get_config, set_config, get_category_for_method
from tools import (
    get_stock_data,
    get_indicators,
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement,
    get_news,
    get_global_news,
    get_insider_sentiment,
    get_insider_transactions,
)


def example_1_default_configuration():
    """示例 1: 使用默认配置"""
    print("=" * 60)
    print("示例 1: 默认配置")
    print("=" * 60)
    
    config = get_config()
    print("\n当前数据源配置:")
    for category, vendor in config["data_vendors"].items():
        print(f"  {category}: {vendor}")
    
    # 显示工具分类
    print("\n工具分类:")
    for category, info in config.get("data_vendors", {}).items():
        print(f"  {category}: {info}")


def example_2_custom_configuration():
    """示例 2: 自定义配置"""
    print("\n" + "=" * 60)
    print("示例 2: 自定义配置")
    print("=" * 60)
    
    # 切换所有数据源到 Alpha Vantage
    custom_config = {
        "data_vendors": {
            "core_stock_apis": "alpha_vantage",
            "technical_indicators": "alpha_vantage",
            "fundamental_data": "alpha_vantage",
            "news_data": "alpha_vantage",
        }
    }
    
    set_config(custom_config)
    print("\n已设置自定义配置，所有数据源切换到 Alpha Vantage")
    
    config = get_config()
    for category, vendor in config["data_vendors"].items():
        print(f"  {category}: {vendor}")


def example_3_multi_vendor_fallback():
    """示例 3: 多源备用策略"""
    print("\n" + "=" * 60)
    print("示例 3: 多源备用策略")
    print("=" * 60)
    
    # 配置主源 + 备用源
    custom_config = {
        "data_vendors": {
            "core_stock_apis": "yfinance,alpha_vantage,local",  # 按优先级
            "technical_indicators": "yfinance,local",
            "fundamental_data": "alpha_vantage,openai",
            "news_data": "alpha_vantage,google,local",
        }
    }
    
    set_config(custom_config)
    print("\n已设置多源备用策略:")
    print("  core_stock_apis: yfinance → alpha_vantage → local")
    print("  technical_indicators: yfinance → local")
    print("  fundamental_data: alpha_vantage → openai")
    print("  news_data: alpha_vantage → google → local")


def example_4_tool_level_override():
    """示例 4: 工具级别覆盖"""
    print("\n" + "=" * 60)
    print("示例 4: 工具级别覆盖")
    print("=" * 60)
    
    config = {
        "data_vendors": {
            "core_stock_apis": "yfinance",
            "technical_indicators": "yfinance",
            "fundamental_data": "alpha_vantage",
            "news_data": "alpha_vantage",
        },
        "tool_vendors": {
            # 特定工具使用特定数据源
            "get_fundamentals": "openai",  # 使用 OpenAI 进行基本面分析
            "get_global_news": "openai",   # 使用 OpenAI 分析全球新闻
        }
    }
    
    set_config(config)
    print("\n已设置工具级别覆盖:")
    print("  get_fundamentals: openai (覆盖默认的 alpha_vantage)")
    print("  get_global_news: openai (覆盖默认的 alpha_vantage)")


def example_5_get_stock_data():
    """示例 5: 获取股票数据"""
    print("\n" + "=" * 60)
    print("示例 5: 获取股票数据")
    print("=" * 60)
    
    print("\n获取 AAPL 的 OHLCV 数据...")
    print("命令: get_stock_data('AAPL', '2024-01-01', '2024-12-31')")
    print("\n模拟输出:")
    
    # 这会调用路由函数
    try:
        result = get_stock_data("AAPL", "2024-01-01", "2024-12-31")
        print(result[:500])  # 只显示前 500 字符
        print("...")
    except Exception as e:
        print(f"错误: {e}")
        print("(这是预期的，因为需要配置 API 密钥或本地数据)")


def example_6_get_indicators():
    """示例 6: 获取技术指标"""
    print("\n" + "=" * 60)
    print("示例 6: 获取技术指标")
    print("=" * 60)
    
    indicators = ["close_50_sma", "close_200_sma", "macd", "rsi"]
    
    for indicator in indicators:
        print(f"\n获取 {indicator}...")
        print(f"命令: get_indicators('AAPL', '{indicator}', '2024-12-31', 30)")
        try:
            result = get_indicators("AAPL", indicator, "2024-12-31", 30)
            print(result[:300])
            print("...")
        except Exception as e:
            print(f"错误: {e}")


def example_7_get_fundamentals():
    """示例 7: 获取基本面数据"""
    print("\n" + "=" * 60)
    print("示例 7: 获取基本面数据")
    print("=" * 60)
    
    print("\n获取公司概况...")
    print("命令: get_fundamentals('AAPL', '2024-12-31')")
    
    print("\n获取资产负债表...")
    print("命令: get_balance_sheet('AAPL', freq='quarterly', curr_date='2024-12-31')")
    
    print("\n获取现金流量表...")
    print("命令: get_cashflow('AAPL', freq='annual', curr_date='2024-12-31')")
    
    print("\n获取利润表...")
    print("命令: get_income_statement('AAPL', freq='quarterly', curr_date='2024-12-31')")
    
    print("\n注: 这些命令需要配置 API 密钥(Alpha Vantage) 或启用本地缓存")


def example_8_get_news():
    """示例 8: 获取新闻和市场情绪"""
    print("\n" + "=" * 60)
    print("示例 8: 获取新闻和市场情绪")
    print("=" * 60)
    
    print("\n获取股票新闻...")
    print("命令: get_news('AAPL', '2024-12-01', '2024-12-31')")
    
    print("\n获取全球新闻...")
    print("命令: get_global_news('2024-12-31', look_back_days=7, limit=5)")
    
    print("\n获取内幕人士情绪...")
    print("命令: get_insider_sentiment('AAPL', '2024-12-31')")
    
    print("\n获取内幕交易...")
    print("命令: get_insider_transactions('AAPL')")


def example_9_category_lookup():
    """示例 9: 工具分类查询"""
    print("\n" + "=" * 60)
    print("示例 9: 工具分类查询")
    print("=" * 60)
    
    methods = [
        "get_stock_data",
        "get_indicators",
        "get_fundamentals",
        "get_balance_sheet",
        "get_cashflow",
        "get_income_statement",
        "get_news",
        "get_global_news",
        "get_insider_sentiment",
        "get_insider_transactions",
    ]
    
    print("\n工具 → 分类映射:")
    for method in methods:
        try:
            category = get_category_for_method(method)
            print(f"  {method:35} → {category}")
        except ValueError as e:
            print(f"  {method:35} → 错误: {e}")


def main():
    """运行所有示例"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "SenTrading 多数据源聚合框架示例" + " " * 14 + "║")
    print("╚" + "=" * 58 + "╝")
    
    # 重置为默认配置
    set_config({})
    
    example_1_default_configuration()
    example_2_custom_configuration()
    example_3_multi_vendor_fallback()
    example_4_tool_level_override()
    example_5_get_stock_data()
    example_6_get_indicators()
    example_7_get_fundamentals()
    example_8_get_news()
    example_9_category_lookup()
    
    print("\n" + "=" * 60)
    print("示例结束")
    print("=" * 60)
    print("\n提示:")
    print("1. 配置 API 密钥来启用在线数据源:")
    print("   export ALPHA_VANTAGE_API_KEY=your_key")
    print("   export OPENAI_API_KEY=your_key")
    print("\n2. 设置本地数据目录来启用离线模式:")
    print("   mkdir -p data/cache")
    print("\n3. 阅读 README.md 了解更多信息")


if __name__ == "__main__":
    main()
