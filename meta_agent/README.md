# 元认知投资决策系统 (Meta-Cognitive Investment Agent)

基于 LangGraph 的多 agent 元认知投资决策系统，实现辩论式协商、二阶思维、GRPO 强化学习。

## 🎯 系统概述

本系统采用 **5 个微 agent + 1 个元认知监督者** 的架构，通过 **辩论式协商** 达成投资决策共识。核心创新在于：

1. **二阶思维**：不仅看数据变化（速度），还要看变化的变化（加速度）
2. **辩论式协商**：避免简单投票，通过 3 轮辩论深度讨论
3. **GRPO 学习**：多尺度回测验证，多目标优化筛选教训
4. **长期投资者人格**：耐心等待、观察清单、高质量筛选

## 📁 项目结构

```
meta_agent/
├── core/
│   ├── state.py          # 状态定义（TypedDict + Pydantic）
│   └── debate.py         # 辩论引擎（3 轮协商流程）
├── agents/
│   ├── base_agent.py     # Agent 基类
│   ├── belief_agent.py   # 三观系统（价值观/风险观/时间观）
│   ├── master_agents.py  # 三位大师（巴菲特/林奇/索罗斯）
│   ├── emotion_agent.py  # 情绪与偏见系统
│   └── meta_agent.py     # 元认知监督者
├── learning/             # GRPO 学习系统（待实现）
│   ├── grpo.py
│   ├── backtest.py
│   ├── lesson_manager.py
│   └── memory.py
└── demo_system.py        # 完整系统演示
```

## 🧠 核心架构

### 5 个微 Agent

1. **三观系统 (BeliefAgent)**
   - 价值取向：价值投资 / 成长投资 / 混合
   - 风险容忍度：0-1
   - 时间周期：短线 / 中线 / 长线
   - 道德过滤：排除不符合伦理的标的

2. **投资大师团队 (MasterAgents)**
   - **巴菲特**：护城河、ROE、估值安全边际
   - **彼得·林奇**：PEG < 1、成长可持续性、10 倍股潜力
   - **索罗斯**：反身性理论、宏观失衡、拐点识别

3. **情绪与偏见系统 (EmotionAgent)**
   - 恐慌贪婪指数：0-100
   - 检测常见偏见：确认偏差、锚定效应、损失厌恶、羊群效应等
   - 二阶情绪监控：情绪变化的加速度

4. **元认知监督者 (MetaCognitiveAgent)**
   - 检测逻辑谬误：滑坡谬误、虚假二分法、循环论证等
   - 评估共识质量：立场一致性 + 信心度 + 推理充分性
   - 二阶思维：监控思维变化的加速度
   - 决定是否启动辩论

### 辩论流程（3 轮）

```
Round 1: 独立表达观点
    ↓
检测冲突
    ↓
Round 2: 针对冲突论证
    ↓
元认知分析
    ↓
Round 3: 调整立场
    ↓
评估共识
```

### 二阶思维实现

**核心理念**：不仅看变化（一阶导数），还要看变化的变化（二阶导数）

| 维度 | 一阶思维 | 二阶思维 |
|------|---------|---------|
| 观点 | 立场变化 | 立场变化的加速度 |
| 情绪 | 恐慌→贪婪 | 情绪波动加速 |
| 教训 | 成功率 | 成功率下降速度 |

```python
# 计算观点加速度
velocity_1 = stance[t1] - stance[t0]
velocity_2 = stance[t2] - stance[t1]
acceleration = velocity_2 - velocity_1  # 二阶导数

if abs(acceleration) > threshold:
    alert("观点转变加速，可能存在过度反应")
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd /home/maosen/dev/SenTrading
pip install -r requirements.txt
```

### 2. 配置环境

```bash
export OPENAI_API_KEY="your-api-key"
```

### 3. 运行演示

```bash
python meta_agent/demo_system.py
```

### 4. 预期输出

```
🧠 初始化元认知投资决策系统...
======================================================================

1️⃣ 创建三观系统...
   ✓ 三观系统 - 风险容忍度: 0.3

2️⃣ 创建投资大师团队...
   ✓ 巴菲特
   ✓ 彼得·林奇
   ✓ 索罗斯

3️⃣ 创建情绪与偏见系统...
   ✓ 情绪与偏见系统

4️⃣ 创建元认知监督者...
   ✓ 元认知监督者

5️⃣ 创建辩论引擎...
   ✓ 辩论引擎已配置

======================================================================
✅ 系统初始化完成

...

📋 最终决策:
  行动: 观望（加入观察清单）
  信心度: 67%
  加权评分: -0.08

🎯 决策流程总结
...
```

## 📊 状态定义

### InvestmentState (TypedDict)

```python
{
    # 输入数据
    "symbol": str,
    "market_data": Dict,
    "fundamental_data": Dict,
    
    # Agent 状态
    "beliefs": Dict,              # BeliefState
    "emotions": Dict,             # EmotionState
    "master_opinions": List[Dict], # MasterOpinion 列表
    
    # 元认知
    "meta_analysis": Dict,        # MetaAnalysis
    "thinking_history": List[str],
    
    # 历史与学习
    "lessons": List[Dict],        # Lesson 列表
    "historical_trades": List[Dict],
    
    # 辩论过程
    "debate_rounds": List[Dict],  # DebateRound 列表
    "consensus_attempts": int,
    
    # 决策输出
    "final_decision": Dict,
    "action": "buy" | "sell" | "hold" | "watch",
    "watch_list_updates": List[Dict]
}
```

## 🎓 实现的核心算法

### 1. 共识质量评估

```python
consensus_quality = (
    stance_consistency * 0.4 +   # 立场一致性
    avg_confidence * 0.3 +        # 平均信心度
    reasoning_quality * 0.3       # 推理充分性
)
```

### 2. 恐慌贪婪指数

```python
fear_greed_index = (
    price_momentum * 0.3 +        # 价格动量
    (1 - volatility) * 0.2 +      # 波动率（反向）
    news_sentiment * 0.3 +        # 新闻情绪
    market_breadth * 0.2          # 市场宽度
)
```

### 3. 冲突检测

- **立场冲突**：同时存在"买入"和"卖出"
- **推理矛盾**：使用相反的关键词（高估 vs 低估）
- **因素分歧**：关注的因素完全不同

## 🔬 GRPO 学习系统（设计）

### 多尺度回测

```python
timeframes = {
    "day": [20, 50, 100],      # 天级别
    "month": [3, 6, 12],       # 月级别
    "year": [1, 3, 5]          # 年级别
}
```

### 多目标优化

```python
objectives = {
    "return": {"weight": 0.4, "target": "maximize"},
    "sharpe_ratio": {"weight": 0.3, "target": "maximize"},
    "max_drawdown": {"weight": 0.2, "target": "minimize"},
    "volatility": {"weight": 0.1, "target": "minimize"}
}
```

### 教训生成流程

```
1. 高温 LLM 生成候选教训（temp=1.2）
2. 多尺度回测验证每个候选
3. 多目标评分
4. 选择 Top-N（N=5-10）
5. 加入教训库
```

## 🎯 长期投资者人格

### 观察清单机制

```python
class WatchListItem:
    symbol: str
    target_price: float       # 目标买入价
    current_price: float
    reason: str
    patience_months: int = 24 # 愿意等待 2 年
    quality_score: float      # 质量评分 0-100
```

### 高门槛筛选

- **机会评分 > 85** 才考虑买入
- **最多持仓 5-10 个**
- **时间加权**：短期 10%，中期 30%，长期 60%

## 🛠️ 技术栈

- **LangGraph**: 多 agent 编排框架
- **Pydantic**: 数据验证
- **OpenAI GPT-4**: LLM 推理引擎
- **Python 3.10+**: 主开发语言

## 📝 待实现功能

### Week 1-2: Core Framework（已完成 ✅）
- [x] 状态管理（state.py）
- [x] Agent 基类（base_agent.py）
- [x] 三观系统（belief_agent.py）
- [x] 大师 Agents（master_agents.py）
- [x] 情绪系统（emotion_agent.py）
- [x] 元认知监督者（meta_agent.py）
- [x] 辩论引擎（debate.py）

### Week 3-4: Learning System（进行中 ⏳）
- [ ] GRPO 实现（grpo.py）
- [ ] 多尺度回测（backtest.py）
- [ ] 教训管理（lesson_manager.py）
- [ ] 记忆系统（memory.py）

### Week 5-6: Integration（待开始 🔜）
- [ ] LangGraph 工作流
- [ ] 数据源集成（Alpha Vantage / yfinance）
- [ ] 持久化存储（Vector DB）

### Week 7-8: Testing & Optimization（待开始 🔜）
- [ ] 单元测试
- [ ] 集成测试
- [ ] 回测验证
- [ ] 性能优化

## 🤝 贡献

欢迎贡献代码、报告 bug、提出功能建议！

## 📄 许可证

MIT License

## 📞 联系方式

- 项目文档：`/home/maosen/dev/SenTrading/MRD/exp_meta_thinking.md`
- 架构设计：参考设计文档中的详细说明

---

**核心创新点总结**：

1. ✅ **二阶思维**：监控思维变化的加速度，避免过度反应
2. ✅ **辩论式协商**：3 轮深度讨论，而非简单投票
3. ⏳ **GRPO 学习**：多尺度回测 + 多目标优化筛选教训
4. ✅ **元认知监督**：检测谬误、评估共识、协调决策
5. ✅ **长期投资人格**：耐心等待、观察清单、高质量筛选
