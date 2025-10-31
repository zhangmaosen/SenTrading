# SenTrading 快速开始指南

## 安装

```bash
# 克隆或下载项目
cd SenTrading

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

## 配置 API 密钥

### Alpha Vantage API

```bash
# 申请免费 API 密钥: https://www.alphavantage.co/support/#api-key
export ALPHA_VANTAGE_API_KEY=your_api_key_here
```

### OpenAI API (可选)

```bash
# 申请 API 密钥: https://platform.openai.com/api-keys
export OPENAI_API_KEY=your_api_key_here
```

## 运行示例

```bash
# 运行完整示例
python example.py

# 输出将显示所有配置选项和使用示例
```

## 基本使用

### 1. 导入工具

```python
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
```

### 2. 获取股票数据

```python
# 获取 AAPL 的 OHLCV 数据
data = get_stock_data(
    symbol="AAPL",
    start_date="2024-01-01",
    end_date="2024-12-31"
)
print(data)
```

### 3. 获取技术指标

```python
# 获取 MACD 指标 (过去 30 天)
macd = get_indicators(
    symbol="AAPL",
    indicator="macd",
    curr_date="2024-12-31",
    look_back_days=30
)
print(macd)
```

### 4. 获取基本面数据

```python
# 获取季度资产负债表
balance_sheet = get_balance_sheet(
    ticker="AAPL",
    freq="quarterly",
    curr_date="2024-12-31"
)
print(balance_sheet)
```

### 5. 获取新闻数据

```python
# 获取 AAPL 的新闻
news = get_news(
    ticker="AAPL",
    start_date="2024-12-01",
    end_date="2024-12-31"
)
print(news)
```

## 自定义配置

### 切换数据源

```python
from dataflows import set_config

# 使用 Alpha Vantage 作为所有数据的主要来源
config = {
    "data_vendors": {
        "core_stock_apis": "alpha_vantage",
        "technical_indicators": "alpha_vantage",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    }
}
set_config(config)
```

### 配置备用数据源

```python
from dataflows import set_config

# YFinance 优先，Alpha Vantage 备用
config = {
    "data_vendors": {
        "core_stock_apis": "yfinance,alpha_vantage",
        "technical_indicators": "yfinance,alpha_vantage",
        "fundamental_data": "alpha_vantage,openai",
        "news_data": "alpha_vantage,google",
    }
}
set_config(config)
```

### 工具级别的配置

```python
from dataflows import set_config

config = {
    "data_vendors": {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    },
    "tool_vendors": {
        # 让特定工具使用特定的数据源
        "get_fundamentals": "openai",
        "get_global_news": "openai",
    }
}
set_config(config)
```

## 支持的技术指标

- `close_50_sma`: 50-日简单移动平均
- `close_200_sma`: 200-日简单移动平均
- `close_10_ema`: 10-日指数移动平均
- `macd`: MACD (动向收敛离散指标)
- `rsi`: RSI (相对强度指标)
- `boll`: 布林线中线
- `atr`: 平均真实幅度

## 数据源对比

| 功能 | YFinance | Alpha Vantage | OpenAI | 本地缓存 |
|------|----------|---------------|--------|---------|
| 股票数据 | ✓ | ✓ | ✗ | ✓ |
| 技术指标 | ✓ | ✓ | ✗ | ✓ |
| 基本面数据 | ✓ | ✓ | ✓ | ✓ |
| 新闻数据 | ✗ | ✓ | ✓ | ✓ |
| 成本 | 免费 | 免费/付费 | 付费 | 免费 |
| 速度 | 快 | 中 | 慢 | 最快 |
| 准确性 | 高 | 高 | 中 | 需维护 |

## 故障排查

### 问题 1: "ALPHA_VANTAGE_API_KEY not set"

**解决方案**: 设置环境变量

```bash
export ALPHA_VANTAGE_API_KEY=your_key
```

### 问题 2: "No module named 'yfinance'"

**解决方案**: 安装依赖

```bash
pip install -r requirements.txt
```

### 问题 3: 数据获取超时

**解决方案**: 
1. 检查网络连接
2. 尝试切换数据源
3. 启用本地缓存

### 问题 4: 获取的数据为空

**解决方案**:
1. 检查股票代码是否正确 (使用大写字母)
2. 检查日期范围是否有效
3. 查看调试日志了解具体错误

## 查看调试日志

```python
from tools import get_stock_data

# 调用任何工具时会自动输出调试信息
data = get_stock_data("AAPL", "2024-01-01", "2024-12-31")

# 输出示例:
# DEBUG: get_stock_data - Primary: [yfinance] | Full fallback order: [yfinance → alpha_vantage → local]
# DEBUG: Attempting PRIMARY vendor 'yfinance' for get_stock_data (attempt #1)
# DEBUG: Calling get_YFin_data_online from vendor 'yfinance'...
# SUCCESS: get_YFin_data_online from vendor 'yfinance' completed successfully
```

## 高级用法

### 配置多个数据源优先级

```python
from dataflows import set_config

# 设置详细的优先级链
config = {
    "data_vendors": {
        "core_stock_apis": "yfinance,alpha_vantage,local",
        "technical_indicators": "yfinance,local",
        "fundamental_data": "alpha_vantage,openai",
        "news_data": "alpha_vantage,google,local",
    }
}
set_config(config)

# 现在当使用 get_stock_data 时:
# 1. 首先尝试 yfinance
# 2. 如果失败，尝试 alpha_vantage
# 3. 如果还是失败，尝试 local
# 4. 如果全部失败，抛出错误
```

## 项目结构

```
SenTrading/
├── dataflows/                     # 数据流实现层
│   ├── __init__.py
│   ├── config.py                 # 配置管理
│   ├── interface.py              # 路由和智能降级
│   ├── y_finance.py              # YFinance 实现
│   ├── alpha_vantage.py          # Alpha Vantage 实现
│   ├── local.py                  # 本地缓存实现
│   ├── openai.py                 # OpenAI 实现
│   └── google.py                 # Google 新闻实现
├── tools/                         # 工具层 (用户接口)
│   ├── __init__.py
│   ├── core_stock_tools.py       # 股票数据工具
│   ├── technical_indicators_tools.py
│   ├── fundamental_data_tools.py
│   └── news_data_tools.py
├── utils/                         # 工具函数
├── example.py                     # 使用示例
├── requirements.txt               # 依赖列表
├── README.md                      # 完整文档
└── QUICKSTART.md                  # 本文件
```

## 下一步

1. **探索示例**: 运行 `python example.py`
2. **阅读文档**: 查看 `README.md` 了解更多细节
3. **尝试 API**: 在你的项目中集成 SenTrading
4. **自定义数据源**: 添加新的数据提供者

## 获取帮助

- 查看 `README.md` 了解完整的 API 文档
- 查看 `example.py` 了解使用示例
- 检查调试日志排查问题
- 查看 `dataflows/` 目录了解数据源实现

祝你使用愉快! 🚀
