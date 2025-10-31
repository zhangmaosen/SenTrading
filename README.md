# SenTrading - Multi-Vendor Data Aggregation Framework

基于 [TradingAgents](https://github.com/TauricResearch/TradingAgents) 架构的交易数据获取框架。

## 项目结构

```
SenTrading/
├── dataflows/              # 数据流实现层
│   ├── __init__.py
│   ├── config.py          # 配置管理
│   ├── interface.py       # 数据源路由和智能降级
│   ├── y_finance.py       # YFinance 数据源实现
│   ├── alpha_vantage.py   # Alpha Vantage 数据源实现
│   ├── local.py           # 本地数据缓存实现
│   ├── openai.py          # OpenAI LLM 数据源实现
│   └── google.py          # Google 新闻数据源实现
├── tools/                 # 工具层包装函数
│   ├── __init__.py
│   ├── core_stock_tools.py           # 股票数据工具
│   ├── technical_indicators_tools.py # 技术指标工具
│   ├── fundamental_data_tools.py     # 基本面数据工具
│   └── news_data_tools.py            # 新闻数据工具
└── utils/                # 工具函数
    └── __init__.py
```

## 数据源支持

### 四大数据类别

#### 1. 核心股票数据 (core_stock_apis)
- **描述**: OHLCV 价格数据
- **支持的数据源**:
  - YFinance
  - Alpha Vantage
  - 本地缓存

#### 2. 技术指标 (technical_indicators)
- **描述**: 技术分析指标
- **支持的指标**:
  - SMA (50, 200)
  - EMA (10)
  - MACD
  - RSI
  - Bollinger Bands
  - ATR
- **支持的数据源**:
  - YFinance
  - Alpha Vantage
  - 本地缓存

#### 3. 基本面数据 (fundamental_data)
- **描述**: 公司财务数据
- **包含的工具**:
  - `get_fundamentals`: 公司概况
  - `get_balance_sheet`: 资产负债表
  - `get_cashflow`: 现金流量表
  - `get_income_statement`: 利润表
- **支持的数据源**:
  - Alpha Vantage
  - OpenAI (LLM 分析)
  - SimFin (本地缓存)

#### 4. 新闻数据 (news_data)
- **描述**: 新闻、内幕交易、市场情绪
- **包含的工具**:
  - `get_news`: 股票新闻
  - `get_global_news`: 全球新闻
  - `get_insider_sentiment`: 内幕人士情绪
  - `get_insider_transactions`: 内幕交易
- **支持的数据源**:
  - Alpha Vantage
  - OpenAI
  - Google News
  - Finnhub (本地缓存)
  - Reddit (本地缓存)

## 数据源映射

```python
VENDOR_METHODS = {
    # 核心股票数据
    "get_stock_data": {
        "alpha_vantage": get_alpha_vantage_stock,
        "yfinance": get_YFin_data_online,
        "local": get_YFin_data,
    },
    # 技术指标
    "get_indicators": {
        "alpha_vantage": get_alpha_vantage_indicator,
        "yfinance": get_stock_stats_indicators_window,
        "local": get_stock_stats_indicators_window
    },
    # 基本面数据
    "get_fundamentals": {
        "alpha_vantage": get_alpha_vantage_fundamentals,
        "openai": get_fundamentals_openai,
    },
    "get_balance_sheet": {
        "alpha_vantage": get_alpha_vantage_balance_sheet,
        "yfinance": get_yfinance_balance_sheet,
        "local": get_simfin_balance_sheet,
    },
    "get_cashflow": {
        "alpha_vantage": get_alpha_vantage_cashflow,
        "yfinance": get_yfinance_cashflow,
        "local": get_simfin_cashflow,
    },
    "get_income_statement": {
        "alpha_vantage": get_alpha_vantage_income_statement,
        "yfinance": get_yfinance_income_statement,
        "local": get_simfin_income_statements,
    },
    # 新闻数据
    "get_news": {
        "alpha_vantage": get_alpha_vantage_news,
        "openai": get_stock_news_openai,
        "google": get_google_news,
        "local": [get_finnhub_news, get_reddit_company_news, get_google_news],
    },
    "get_global_news": {
        "openai": get_global_news_openai,
        "local": get_reddit_global_news
    },
    "get_insider_sentiment": {
        "local": get_finnhub_company_insider_sentiment
    },
    "get_insider_transactions": {
        "alpha_vantage": get_alpha_vantage_insider_transactions,
        "yfinance": get_yfinance_insider_transactions,
        "local": get_finnhub_company_insider_transactions,
    },
}
```

## 配置系统

### 默认配置

```python
DEFAULT_CONFIG = {
    "data_vendors": {
        "core_stock_apis": "yfinance",       # 股票数据默认源
        "technical_indicators": "yfinance",  # 技术指标默认源
        "fundamental_data": "alpha_vantage", # 基本面默认源
        "news_data": "alpha_vantage",        # 新闻默认源
    },
    "tool_vendors": {
        # 工具级别的覆盖 (优先级高于分类级别)
        # 示例: "get_stock_data": "alpha_vantage",
    },
}
```

### 配置方式

```python
from dataflows import get_config, set_config

# 获取当前配置
config = get_config()

# 设置自定义配置
custom_config = {
    "data_vendors": {
        "core_stock_apis": "alpha_vantage",
        "technical_indicators": "alpha_vantage",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    }
}
set_config(custom_config)

# 或在工具级别设置特定数据源
custom_config["tool_vendors"]["get_fundamentals"] = "openai"
set_config(custom_config)
```

## 数据路由和智能降级

`route_to_vendor()` 函数实现了智能路由机制:

1. **优先级设置**: 使用配置的主要数据源
2. **自动降级**: 如果主数据源失败，自动尝试备选数据源
3. **错误处理**: 记录所有错误并继续尝试其他源
4. **结果整合**: 返回单个结果或合并多个数据源的结果

### 路由示例

```python
from tools import get_stock_data

# 如果 yfinance 失败，自动尝试 alpha_vantage，再尝试 local
data = get_stock_data("AAPL", "2024-01-01", "2024-12-31")
```

## 使用示例

### 1. 获取股票数据

```python
from tools import get_stock_data

# 获取 AAPL 在指定日期范围内的 OHLCV 数据
data = get_stock_data("AAPL", "2024-01-01", "2024-12-31")
print(data)
```

### 2. 获取技术指标

```python
from tools import get_indicators

# 获取 AAPL 的 MACD 指标（过去 30 天）
macd = get_indicators("AAPL", "macd", "2024-12-31", 30)
print(macd)

# 获取其他指标
sma_50 = get_indicators("AAPL", "close_50_sma", "2024-12-31", 50)
rsi = get_indicators("AAPL", "rsi", "2024-12-31", 14)
```

### 3. 获取基本面数据

```python
from tools import (
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement
)

# 获取公司概况
fundamentals = get_fundamentals("AAPL", "2024-12-31")

# 获取财务报表
balance_sheet = get_balance_sheet("AAPL", freq="quarterly", curr_date="2024-12-31")
cashflow = get_cashflow("AAPL", freq="annual", curr_date="2024-12-31")
income_stmt = get_income_statement("AAPL", freq="quarterly", curr_date="2024-12-31")
```

### 4. 获取新闻和情绪数据

```python
from tools import (
    get_news,
    get_global_news,
    get_insider_sentiment,
    get_insider_transactions
)

# 获取股票新闻
news = get_news("AAPL", "2024-12-01", "2024-12-31")

# 获取全球新闻
global_news = get_global_news("2024-12-31", look_back_days=7, limit=5)

# 获取内幕人士情绪
insider_sentiment = get_insider_sentiment("AAPL", "2024-12-31")

# 获取内幕交易
insider_trans = get_insider_transactions("AAPL")
```

## 支持的数据源

### Alpha Vantage
**优点**:
- 同时支持股票、指标、基本面、新闻数据
- 提供 60 次/分钟的高速率限制
- 可免费试用

**配置**:
```bash
export ALPHA_VANTAGE_API_KEY=your_api_key
```

### YFinance
**优点**:
- 完全免费
- 快速稳定
- 适合大量请求

### OpenAI
**优点**:
- LLM 支持的数据分析
- 自然语言理解

**配置**:
```bash
export OPENAI_API_KEY=your_api_key
```

### 本地缓存
**优点**:
- 完全离线
- 最快的响应速度
- 适合回测

## 高级特性

### 多数据源策略

```python
from dataflows import set_config

# 策略 1: 主要使用 Alpha Vantage，备用 YFinance
config = {
    "data_vendors": {
        "core_stock_apis": "alpha_vantage,yfinance",  # 逗号分隔
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage,google",
    }
}
set_config(config)
```

### 调试模式

所有路由调用都会输出调试信息:

```
DEBUG: get_stock_data - Primary: [yfinance] | Full fallback order: [yfinance → alpha_vantage → local]
DEBUG: Attempting PRIMARY vendor 'yfinance' for get_stock_data (attempt #1)
DEBUG: Calling get_YFin_data_online from vendor 'yfinance'...
SUCCESS: get_YFin_data_online from vendor 'yfinance' completed successfully
SUCCESS: Vendor 'yfinance' succeeded - Got 1 result(s)
DEBUG: Stopping after successful vendor 'yfinance' (single-vendor config)
FINAL: Method 'get_stock_data' completed with 1 result(s) from 1 vendor attempt(s)
```

## 错误处理

框架自动处理以下错误情况:

1. **API 限流**: 自动切换到备选数据源
2. **网络错误**: 记录日志并继续尝试
3. **无效参数**: 返回错误消息
4. **所有源都失败**: 抛出 RuntimeError

## 扩展开发

### 添加新的数据源

1. 在 `dataflows/` 目录创建新文件 `new_vendor.py`
2. 实现所需的函数（例如 `get_stock_data`, `get_indicators` 等）
3. 在 `interface.py` 中的 `_initialize_vendor_methods()` 中注册

### 添加新工具

1. 在 `tools/` 目录创建新文件 `new_tool.py`
2. 使用 `route_to_vendor()` 调用数据源
3. 在 `tools/__init__.py` 中导出

## 最佳实践

1. **使用分类级配置**: 为每个数据类别设置合适的默认源
2. **启用多源备用**: 在生产环境中配置备用数据源
3. **监控调试日志**: 了解数据源切换情况
4. **实现缓存**: 在高频调用时使用本地缓存
5. **API 密钥管理**: 使用环境变量管理敏感信息

## 参考

- [TradingAgents 项目](https://github.com/TauricResearch/TradingAgents)
- [Alpha Vantage API 文档](https://www.alphavantage.co/documentation/)
- [YFinance 文档](https://github.com/ranaroussi/yfinance)
- [OpenAI API 文档](https://platform.openai.com/docs)

## 许可

基于 TradingAgents 的 Apache-2.0 许可证

## 贡献

欢迎提交 Issue 和 Pull Request!
