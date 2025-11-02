# LangGraph Tool Calling - 快速上手

## ✅ 已完成（2025-11-02）

成功为投资系统添加了 **Tool Calling 能力**，基于 LangGraph 和 dataflows。

## 📦 核心文件

```
meta_agent/
├── tools/
│   ├── __init__.py
│   └── data_tools.py           # 8个数据获取工具
├── core/
│   └── graph.py                # LangGraph 工作流
└── test_tools_basic.py         # 测试脚本
```

## 🔧 8个工具

| 工具 | 功能 | 状态 |
|------|------|------|
| get_stock_data_tool | 价格数据 | ⏳ 需调整 |
| get_fundamentals_tool | 基本面 | ✅ 已验证 |
| get_balance_sheet_tool | 资产负债表 | ⏳ 需调整 |
| get_cashflow_tool | 现金流 | ⏳ 需调整 |
| get_income_statement_tool | 利润表 | ⏳ 需调整 |
| get_technical_indicators_tool | 技术指标 | ⏳ 需调整 |
| get_news_tool | 新闻 | ⏳ 需调整 |
| get_insider_transactions_tool | 内部人交易 | ⏳ 需调整 |

## ✅ 验证成功

```bash
$ python meta_agent/test_tools_basic.py

✓ get_fundamentals_tool(AAPL) 
  返回 2525 字符数据
  包含: Symbol, PE, ROE, MarketCap 等
```

## 📊 工作流架构

```
Start → Agent(决策) ⇄ Tools(执行) → Analyze(综合) → END
```

- **Agent**: Ollama qwen3:30b 决定调用哪些工具
- **Tools**: 调用 dataflows 获取真实数据
- **Analyze**: 生成投资建议

## 🎯 当前状态

- ✅ LangGraph 框架搭建完成
- ✅ 工具定义和注册完成
- ✅ 基础测试通过（get_fundamentals_tool）
- ⏳ 需要调整部分工具参数以匹配 dataflows 签名

## 🚀 下一步

1. **参数适配**: 修正所有工具参数以匹配 dataflows 实际签名
2. **完整测试**: 验证所有 8 个工具
3. **集成演示**: 运行完整的 LangGraph 工作流
4. **Agent 集成**: 集成到 MasterAgent 的 analyze() 方法

## 💡 使用示例

```python
# 直接调用工具
from meta_agent.tools.data_tools import get_fundamentals_tool

result = get_fundamentals_tool.invoke({"symbol": "AAPL"})
print(result)  # 完整的基本面数据

# 使用 LangGraph 工作流（待完善）
from meta_agent.core.graph import run_investment_analysis

result = run_investment_analysis("AAPL", "fundamental")
```

## 📚 文档

- 详细指南: `TOOL_CALLING_GUIDE.md`
- 进度报告: `PROGRESS.md` (已更新至35%)

---

**进度**: Week 1-2 核心框架 35% (新增Tool Calling基础)

*更新时间: 2025-11-02*
