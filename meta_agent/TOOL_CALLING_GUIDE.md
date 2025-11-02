# LangGraph Tool Calling 集成文档

## 📦 安装依赖

```bash
# 安装 LangGraph 和相关依赖
pip install langgraph langchain-core langchain-community

# 或使用 conda
conda install -c conda-forge langgraph langchain-core
```

## 🏗️ 架构设计

### 1. 工具层 (`meta_agent/tools/data_tools.py`)

基于 `dataflows/` 封装了 8 个核心工具：

- **价格数据**:
  - `get_stock_data_tool`: OHLCV 价格数据
  - `get_technical_indicators_tool`: 技术指标 (SMA, RSI, MACD, BBANDS)

- **基本面数据**:
  - `get_fundamentals_tool`: PE, ROE, 市值等
  - `get_balance_sheet_tool`: 资产负债表
  - `get_cashflow_tool`: 现金流量表
  - `get_income_statement_tool`: 利润表

- **新闻情绪**:
  - `get_news_tool`: 公司新闻
  - `get_insider_transactions_tool`: 内部人交易

### 2. 工作流层 (`meta_agent/core/graph.py`)

LangGraph 状态机设计：

```
┌─────────┐
│  Start  │
└────┬────┘
     │
     ▼
┌─────────────┐
│   Agent     │ ◄──────┐
│  (决策中心)  │        │
└────┬────────┘        │
     │                 │
     ▼ (需要数据)      │
┌─────────────┐        │
│   Tools     │        │
│  (执行工具)  │────────┘
└─────────────┘
     │
     ▼ (数据充足)
┌─────────────┐
│   Analyze   │
│  (最终分析)  │
└────┬────────┘
     │
     ▼
┌─────────┐
│   END   │
└─────────┘
```

**状态定义**:
```python
class AgentState(TypedDict):
    messages: Sequence[BaseMessage]  # 消息历史
    symbol: str                      # 股票代码
    analysis_type: str               # 分析类型
    collected_data: Dict             # 已收集数据
    final_analysis: str              # 最终分析
```

**核心节点**:

1. **Agent Node**: 
   - 分析当前状态
   - 决定需要哪些工具
   - 调用 Ollama qwen3:30b 进行推理

2. **Tool Executor Node**:
   - 执行工具调用
   - 保存结果到 `collected_data`
   - 创建 ToolMessage

3. **Analysis Node**:
   - 综合所有数据
   - 生成结构化分析报告
   - 输出 JSON 格式结果

**路由逻辑**:
```python
def should_continue(state):
    if 还有工具未调用:
        return "tools"
    elif 数据收集完成:
        return "analyze"
    else:
        return "end"
```

## 📊 使用示例

### 基础用法

```python
from meta_agent.core.graph import run_investment_analysis

# 运行综合分析
result = run_investment_analysis(
    symbol="AAPL",
    analysis_type="comprehensive"
)

print("收集的数据:", result["collected_data"].keys())
print("最终分析:", result["final_analysis"])
```

### 演示脚本

```bash
cd /home/maosen/dev/SenTrading
python meta_agent/demo_tool_calling.py
```

### 集成到现有 Agent

```python
from meta_agent.agents.master_agents import BuffettAgent
from meta_agent.tools.data_tools import ALL_TOOLS

# 为 BuffettAgent 添加工具能力
buffett = BuffettAgent()
buffett.tools = ALL_TOOLS

# 使用工具获取数据
symbol = "TSLA"
fundamentals = buffett.tools[2].invoke({"symbol": symbol})  # get_fundamentals_tool
```

## 🔧 配置

工具会自动使用 `dataflows/interface.py` 的配置：

```python
# config.py
DATA_VENDORS = {
    "core_stock_apis": "yfinance",
    "fundamental_data": "alpha_vantage",
    "news_data": "google",
    "technical_indicators": "yfinance"
}
```

## 🎯 工作流程

1. **用户请求**: "分析 AAPL"

2. **Agent 决策**: 
   ```
   需要获取: fundamentals, balance_sheet, news
   ```

3. **工具执行**:
   ```
   调用 get_fundamentals_tool(AAPL)
   调用 get_balance_sheet_tool(AAPL)
   调用 get_news_tool(AAPL)
   ```

4. **数据收集**:
   ```json
   {
     "get_fundamentals_tool": {...},
     "get_balance_sheet_tool": {...},
     "get_news_tool": [...]
   }
   ```

5. **最终分析**:
   ```json
   {
     "symbol": "AAPL",
     "stance": "买入",
     "confidence": 0.75,
     "rationale": "...",
     "key_metrics": {...},
     "risks": [...],
     "opportunities": [...]
   }
   ```

## 🚀 高级特性

### 1. 自定义工具

```python
from langchain_core.tools import tool

@tool
def get_competitor_analysis(symbol: str) -> str:
    """分析竞争对手"""
    # 你的实现
    pass

# 添加到工具列表
from meta_agent.tools.data_tools import ALL_TOOLS
ALL_TOOLS.append(get_competitor_analysis)
```

### 2. 并行工具调用

```python
# 在 tool_executor 中实现
import asyncio

async def execute_tools_parallel(tools, symbol):
    tasks = [tool.ainvoke({"symbol": symbol}) for tool in tools]
    results = await asyncio.gather(*tasks)
    return results
```

### 3. 工具调用缓存

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_tool_call(tool_name, symbol, **kwargs):
    return TOOL_DICT[tool_name].invoke({"symbol": symbol, **kwargs})
```

## 🐛 调试

启用详细日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 在 graph.py 中会输出：
# 📞 调用工具: get_fundamentals_tool(AAPL)
# ✅ get_fundamentals_tool 完成
```

## 📈 性能优化

1. **批量获取**: 一次调用获取多个股票
2. **缓存**: 避免重复调用相同数据
3. **异步**: 并行执行独立工具
4. **流式**: 使用 LangGraph 的流式输出

## 🔗 与现有系统集成

### 集成到 MasterAgent

```python
# meta_agent/agents/base_agent.py

from meta_agent.tools.data_tools import ALL_TOOLS

class MasterAgent(BaseAgent):
    def __init__(self, ..., use_tools=True):
        super().__init__(...)
        self.tools = ALL_TOOLS if use_tools else []
    
    def analyze_with_tools(self, symbol: str):
        """使用工具增强的分析"""
        from meta_agent.core.graph import run_investment_analysis
        
        result = run_investment_analysis(symbol, "comprehensive")
        return self.synthesize_analysis(result)
```

### 集成到辩论系统

```python
# meta_agent/core/debate.py

def enhanced_debate(symbol: str, masters: List[MasterAgent]):
    # 1. 所有大师使用工具收集数据
    for master in masters:
        master.collect_data(symbol)  # 内部使用 LangGraph
    
    # 2. 基于真实数据进行辩论
    debate_result = conduct_debate(masters, symbol)
    
    return debate_result
```

## 📚 参考资料

- [LangGraph 文档](https://langchain-ai.github.io/langgraph/)
- [LangChain Tools](https://python.langchain.com/docs/modules/agents/tools/)
- [dataflows 接口设计](../../dataflows/interface.py)
