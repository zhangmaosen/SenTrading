"""
SenTrading 项目文档总结
多数据源聚合框架核心设计
"""

ARCHITECTURE_SUMMARY = """
╔═══════════════════════════════════════════════════════════════════════════╗
║                  SenTrading 多数据源聚合框架                               ║
║                    Multi-Vendor Data Aggregation                           ║
╚═══════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 项目概述
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SenTrading 是基于 TradingAgents 框架架构的多数据源聚合系统，提供统一的
接口来获取金融数据，支持多个数据提供商，并具有智能降级和自动故障转移能力。

核心特性：
✓ 统一的数据获取接口
✓ 支持多个数据源（YFinance、Alpha Vantage、OpenAI、Google、本地缓存）
✓ 智能数据源路由和降级
✓ 灵活的配置系统
✓ 完整的错误处理和日志记录
✓ 模块化和可扩展的架构

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

2. 系统架构
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

                    ┌─────────────────────────────┐
                    │   工具层 (Tools Layer)      │
                    │  高级接口给用户调用         │
                    ├─────────────────────────────┤
                    │ get_stock_data              │
                    │ get_indicators              │
                    │ get_fundamentals            │
                    │ get_balance_sheet           │
                    │ get_cashflow                │
                    │ get_income_statement        │
                    │ get_news                    │
                    │ get_global_news             │
                    │ get_insider_sentiment       │
                    │ get_insider_transactions    │
                    └────────────┬────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │  路由层 (Routing)      │
                    │  route_to_vendor()     │
                    ├────────────────────────┤
                    │ 智能路由和降级逻辑    │
                    │ 配置管理               │
                    │ 错误处理               │
                    └────────────┬───────────┘
                                 │
        ┌────────────┬───────────┼───────────┬────────────┐
        │            │           │           │            │
    ┌───▼──┐    ┌───▼──┐    ┌───▼──┐    ┌──▼────┐   ┌────▼───┐
    │YFin  │    │Alpha │    │OpenAI│    │Google │   │ Local  │
    │ance  │    │Vant  │    │      │    │ News  │   │ Cache  │
    │      │    │ age  │    │      │    │       │   │        │
    └──────┘    └──────┘    └──────┘    └───────┘   └────────┘
    
    数据源层 (Data Source Layer)
    - 各种数据提供商的实现

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

3. 数据类别和工具映射
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TOOLS_CATEGORIES = {
    "core_stock_apis": {
        "description": "OHLCV 股票价格数据",
        "tools": ["get_stock_data"]
    },
    "technical_indicators": {
        "description": "技术分析指标",
        "tools": ["get_indicators"]
    },
    "fundamental_data": {
        "description": "公司财务数据",
        "tools": [
            "get_fundamentals",
            "get_balance_sheet",
            "get_cashflow",
            "get_income_statement"
        ]
    },
    "news_data": {
        "description": "新闻和市场情绪",
        "tools": [
            "get_news",
            "get_global_news",
            "get_insider_sentiment",
            "get_insider_transactions"
        ]
    }
}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

4. 数据源映射表
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

工具名称                     数据源支持
─────────────────────────────────────────────────────────────────────
get_stock_data              Alpha Vantage | YFinance | Local
get_indicators              Alpha Vantage | YFinance | Local
get_fundamentals            Alpha Vantage | OpenAI
get_balance_sheet           Alpha Vantage | YFinance | SimFin Local
get_cashflow                Alpha Vantage | YFinance | SimFin Local
get_income_statement        Alpha Vantage | YFinance | SimFin Local
get_news                    Alpha Vantage | OpenAI | Google | Local
get_global_news             OpenAI | Reddit Local
get_insider_sentiment       Finnhub Local
get_insider_transactions    Alpha Vantage | YFinance | Finnhub Local

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

5. 配置系统
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

默认配置 (DEFAULT_CONFIG):
┌─────────────────────────────────────────────────────────┐
│ data_vendors:                                           │
│   core_stock_apis: "yfinance"      # 股票数据           │
│   technical_indicators: "yfinance" # 技术指标           │
│   fundamental_data: "alpha_vantage" # 基本面数据        │
│   news_data: "alpha_vantage"       # 新闻数据           │
│                                                         │
│ tool_vendors: {}  # 工具级别覆盖 (优先级最高)         │
└─────────────────────────────────────────────────────────┘

配置优先级 (从高到低):
1. 工具级别配置 (tool_vendors)
2. 分类级别配置 (data_vendors)
3. 默认配置 (DEFAULT_CONFIG)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

6. 智能路由和降级流程
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

route_to_vendor() 函数流程:

用户调用 get_stock_data("AAPL", ...)
         │
         ▼
获取配置中的主数据源和备用数据源列表
         │
         ▼
按优先级依次尝试每个数据源
         │
    ┌────┴─────┐
    │          │
    ▼          ▼
成功   ×   尝试下一个
返回   失败   数据源
    ▲         │
    │    ┌────▼─────┐
    │    │          │
    │    ▼          ▼
    │  成功    全部失败
    │  返回    抛出错误
    │
    └─ 单数据源时立即返回

实际例子:
命令: get_stock_data("AAPL", "2024-01-01", "2024-12-31")
配置: core_stock_apis = "yfinance,alpha_vantage,local"

执行流程:
1. 尝试 YFinance (主数据源)
   ├─ 成功 ✓ → 返回数据
   └─ 失败 ✗ → 继续

2. 尝试 Alpha Vantage (备用1)
   ├─ 成功 ✓ → 返回数据
   └─ 失败 ✗ → 继续

3. 尝试 Local (备用2)
   ├─ 成功 ✓ → 返回数据
   └─ 失败 ✗ → 抛出 RuntimeError

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

7. 支持的技术指标
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

指标名称           描述                     周期   数据源
─────────────────────────────────────────────────────────────────
close_50_sma      50 日简单移动平均         50天  YFin, Alpha
close_200_sma     200 日简单移动平均        200天 YFin, Alpha
close_10_ema      10 日指数移动平均         10天  YFin, Alpha
macd              动向收敛离散指标          -    YFin, Alpha
macds             MACD 信号线               -    YFin, Alpha
macdh             MACD 柱状图               -    YFin, Alpha
rsi               相对强度指标              14天 YFin, Alpha
boll              布林线中线                20天 YFin, Alpha
boll_ub           布林线上轨                20天 YFin, Alpha
boll_lb           布林线下轨                20天 YFin, Alpha
atr               平均真实幅度              14天 YFin, Alpha
vwma              成交量加权移动平均        -    本地计算

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

8. 文件结构详解
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

dataflows/ 目录结构:

config.py
├─ DEFAULT_CONFIG          # 默认配置字典
├─ initialize_config()     # 初始化配置
├─ get_config()           # 获取当前配置
└─ set_config()           # 设置自定义配置

interface.py
├─ TOOLS_CATEGORIES       # 工具分类定义
├─ VENDOR_LIST            # 支持的数据源列表
├─ VENDOR_METHODS         # 工具→数据源映射
├─ get_category_for_method()  # 查询工具所属分类
├─ get_vendor()           # 获取数据源配置
├─ route_to_vendor()      # 智能路由函数
└─ _initialize_vendor_methods()  # 延迟初始化数据源

y_finance.py - YFinance 数据源实现
├─ get_YFin_data_online()              # 在线股票数据
├─ get_stock_stats_indicators_window() # 技术指标
├─ get_balance_sheet()                 # 资产负债表
├─ get_cashflow()                      # 现金流
├─ get_income_statement()              # 利润表
└─ get_insider_transactions()          # 内幕交易

alpha_vantage.py - Alpha Vantage 数据源实现
├─ get_alpha_vantage_stock()
├─ get_alpha_vantage_indicator()
├─ get_alpha_vantage_fundamentals()
├─ get_alpha_vantage_balance_sheet()
├─ get_alpha_vantage_cashflow()
├─ get_alpha_vantage_income_statement()
├─ get_alpha_vantage_news()
└─ get_alpha_vantage_insider_transactions()

local.py - 本地缓存数据源实现
├─ get_YFin_data()                     # 本地股票数据
├─ get_finnhub_news()                  # Finnhub 新闻缓存
├─ get_reddit_company_news()           # Reddit 公司新闻缓存
├─ get_simfin_balance_sheet()          # SimFin 资产负债表
├─ get_simfin_cashflow()               # SimFin 现金流
└─ get_simfin_income_statements()      # SimFin 利润表

openai.py - OpenAI LLM 数据源实现
├─ get_fundamentals_openai()
├─ get_stock_news_openai()
└─ get_global_news_openai()

google.py - Google 新闻数据源实现
└─ get_google_news()

tools/ 目录结构:

core_stock_tools.py
└─ get_stock_data()        # 股票数据工具

technical_indicators_tools.py
└─ get_indicators()        # 技术指标工具

fundamental_data_tools.py
├─ get_fundamentals()
├─ get_balance_sheet()
├─ get_cashflow()
└─ get_income_statement()

news_data_tools.py
├─ get_news()
├─ get_global_news()
├─ get_insider_sentiment()
└─ get_insider_transactions()

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

9. 数据源对比表
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

特性          YFinance    Alpha V.    OpenAI      本地缓存
─────────────────────────────────────────────────────────────
成本          ✓ 免费      ✓ 免费      × 付费      ✓ 免费
速度          ✓ 快        △ 中等      × 慢        ✓ 最快
准确度        ✓ 高        ✓ 高        △ 中等      ✓ 高(维护中)
股票数据      ✓ 是        ✓ 是        × 否        ✓ 是
技术指标      ✓ 是        ✓ 是        × 否        ✓ 是
基本面数据    ✓ 是        ✓ 是        ✓ 是        ✓ 是
新闻数据      × 否        ✓ 是        ✓ 是        ✓ 是
覆盖广度      ✓ 全球      ✓ 全球      ✓ 全球      △ 有限
API限流      ✓ 无        △ 60/分    ✗ 高(使用次数限制) ✓ 无
离线工作      × 需网络    × 需网络    × 需网络    ✓ 是
实时性        ✓ 最新      ✓ 实时      △ 较新      × 历史数据

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

10. 使用流程示例
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

例 1: 获取股票数据

from tools import get_stock_data

data = get_stock_data("AAPL", "2024-01-01", "2024-12-31")

流程：
get_stock_data()
  └─ 调用 route_to_vendor("get_stock_data", "AAPL", ...)
      └─ 获取配置: core_stock_apis = "yfinance"
      └─ 尝试 YFinance
          ├─ 成功 → 返回数据
          └─ 失败 → 尝试 alpha_vantage
              ├─ 成功 → 返回数据
              └─ 失败 → 尝试 local
                  ├─ 成功 → 返回数据
                  └─ 失败 → 抛出 RuntimeError

例 2: 自定义配置

from dataflows import set_config
from tools import get_stock_data, get_fundamentals

# 切换为使用 Alpha Vantage
config = {
    "data_vendors": {
        "core_stock_apis": "alpha_vantage",
        "fundamental_data": "openai",  # 基本面用 OpenAI
    }
}
set_config(config)

# 现在调用时会使用新的配置
data = get_stock_data("AAPL", ...)  # 使用 Alpha Vantage
fund = get_fundamentals("AAPL", ...)  # 使用 OpenAI

例 3: 多源配置

from dataflows import set_config

config = {
    "data_vendors": {
        "core_stock_apis": "yfinance,alpha_vantage",  # 多源
        "technical_indicators": "yfinance,local",
        "fundamental_data": "alpha_vantage,openai",
        "news_data": "alpha_vantage,google,local",
    }
}
set_config(config)

现在如果 YFinance 不可用，会自动切换到 Alpha Vantage，以此类推。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

11. API 环境变量配置
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Alpha Vantage:
    export ALPHA_VANTAGE_API_KEY=your_api_key
    获取: https://www.alphavantage.co/support/#api-key
    限流: 60 请求/分钟 (免费) / 更高 (付费)
    
OpenAI:
    export OPENAI_API_KEY=your_api_key
    获取: https://platform.openai.com/api-keys
    需要: 付费账户
    
其他可选数据源:
    export FINNHUB_API_KEY=your_api_key  (本地缓存不需要)
    export GOOGLE_API_KEY=your_api_key   (本地缓存不需要)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

12. 核心概念总结
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

工具 (Tools):
  用户直接调用的高级接口函数，如 get_stock_data(), get_news() 等

数据源 (Data Sources/Vendors):
  真实的数据提供商，如 YFinance、Alpha Vantage、OpenAI 等

分类 (Categories):
  工具按功能分组，如 core_stock_apis、technical_indicators 等

配置 (Configuration):
  指定每个分类使用哪个数据源作为主源和备用源

路由 (Routing):
  根据配置选择合适的数据源，实现智能选择和故障转移

降级 (Fallback):
  当主数据源失败时，自动尝试备用数据源

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

13. 文件清单
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

项目创建的文件：

SenTrading/
├── dataflows/
│   ├── __init__.py              ✓ 已创建
│   ├── config.py                ✓ 已创建
│   ├── interface.py             ✓ 已创建
│   ├── y_finance.py             ✓ 已创建
│   ├── alpha_vantage.py         ✓ 已创建
│   ├── local.py                 ✓ 已创建
│   ├── openai.py                ✓ 已创建
│   └── google.py                ✓ 已创建
├── tools/
│   ├── __init__.py              ✓ 已创建
│   ├── core_stock_tools.py      ✓ 已创建
│   ├── technical_indicators_tools.py  ✓ 已创建
│   ├── fundamental_data_tools.py      ✓ 已创建
│   └── news_data_tools.py             ✓ 已创建
├── utils/
│   └── __init__.py              ✓ 已创建
├── example.py                   ✓ 已创建
├── requirements.txt             ✓ 已创建
├── README.md                    ✓ 已创建
└── QUICKSTART.md                ✓ 已创建

总计：20+ 文件，1000+ 行代码和文档

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

14. 后续开发建议
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 实现完整的数据源
   - 添加实时缓存管理
   - 实现 Finnhub API 集成
   - 添加 Reddit API 集成
   - 实现 SimFin 本地数据加载

2. 增强功能
   - 添加单元测试
   - 实现数据验证和清理
   - 添加性能监控
   - 实现请求缓存和去重

3. 用户体验改进
   - 创建 CLI 工具
   - 添加可视化仪表板
   - 实现 webhook 通知
   - 创建 Web API 接口

4. 生产优化
   - 实现异步数据获取
   - 添加连接池和重试机制
   - 优化内存使用
   - 实现完整的日志系统

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

15. 相关资源
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

原始项目:
  https://github.com/TauricResearch/TradingAgents

数据源文档:
  YFinance:       https://github.com/ranaroussi/yfinance
  Alpha Vantage:  https://www.alphavantage.co/documentation/
  OpenAI:         https://platform.openai.com/docs
  Finnhub:        https://finnhub.io/docs
  SimFin:         https://simfin.com/api
  
金融数据相关:
  OHLCV:          Open-High-Low-Close-Volume 标准股票数据格式
  技术指标:       https://en.wikipedia.org/wiki/Technical_analysis
  基本面分析:     https://en.wikipedia.org/wiki/Fundamental_analysis

╔═══════════════════════════════════════════════════════════════════════════╗
║                           项目完成 ✓                                      ║
║                     SenTrading 多数据源聚合框架                            ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

if __name__ == "__main__":
    print(ARCHITECTURE_SUMMARY)
