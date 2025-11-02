"""
简化版 Tool Calling 演示
展示如何使用工具进行投资分析
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from meta_agent.tools.data_tools import (
    get_stock_data_tool,
    get_fundamentals_tool,
    get_balance_sheet_tool,
    get_technical_indicators_tool,
    get_news_tool
)
from meta_agent.utils.llm_provider import get_llm_provider
import json


def demo_manual_tool_analysis(symbol: str):
    """手动使用工具进行分析"""
    print("\n" + "="*70)
    print(f"🔍 手动工具调用演示 - {symbol}")
    print("="*70 + "\n")
    
    # 1. 收集数据
    print("📊 第1步: 收集数据\n")
    
    collected_data = {}
    
    print(f"1️⃣ 获取价格数据...")
    collected_data['price'] = get_stock_data_tool.invoke({"symbol": symbol})
    print(f"   ✅ 获取 {len(collected_data['price'])} 字符\n")
    
    print(f"2️⃣ 获取基本面...")
    collected_data['fundamentals'] = get_fundamentals_tool.invoke({"symbol": symbol})
    print(f"   ✅ 获取 {len(collected_data['fundamentals'])} 字符\n")
    
    print(f"3️⃣ 获取技术指标...")
    collected_data['indicators'] = get_technical_indicators_tool.invoke({
        "symbol": symbol,
        "indicator": "rsi_30",
        "window": 30
    })
    print(f"   ✅ 获取 {len(collected_data['indicators'])} 字符\n")
    
    print(f"4️⃣ 获取资产负债表...")
    collected_data['balance_sheet'] = get_balance_sheet_tool.invoke({
        "symbol": symbol,
        "period": "quarterly"
    })
    print(f"   ✅ 获取 {len(collected_data['balance_sheet'])} 字符\n")
    
    print(f"5️⃣ 获取新闻...")
    collected_data['news'] = get_news_tool.invoke({
        "symbol": symbol,
        "days_back": 7
    })
    print(f"   ✅ 获取 {len(collected_data['news'])} 字符\n")
    
    # 2. LLM 分析
    print("="*70)
    print("🤖 第2步: LLM 综合分析\n")
    
    # 准备数据摘要（截断以节省token）
    data_summary = f"""
收集到的 {symbol} 投资数据：

1. 价格数据 ({len(collected_data['price'])} 字符):
{collected_data['price'][:300]}...

2. 基本面数据 ({len(collected_data['fundamentals'])} 字符):
{collected_data['fundamentals'][:500]}...

3. 技术指标 - RSI_30 ({len(collected_data['indicators'])} 字符):
{collected_data['indicators'][:300]}...

4. 资产负债表 ({len(collected_data['balance_sheet'])} 字符):
{collected_data['balance_sheet'][:500]}...

5. 最新新闻 ({len(collected_data['news'])} 字符):
{collected_data['news'][:200]}...
"""
    
    # 调用 LLM 分析
    llm = get_llm_provider(provider="ollama")
    
    prompt = f"""请基于以下收集的数据，对 {symbol} 进行投资分析：

{data_summary}

请提供：
1. 综合评估（基本面、技术面、情绪面）
2. 投资建议（买入/观望/卖出）
3. 关键风险点
4. 信心度 (0-1)

输出格式（JSON）：
{{
    "symbol": "{symbol}",
    "stance": "买入/观望/卖出",
    "confidence": 0.0-1.0,
    "rationale": "详细分析",
    "key_strengths": ["优势1", "优势2"],
    "key_risks": ["风险1", "风险2"],
    "technical_signal": "超买/中性/超卖"
}}
"""
    
    response = llm.chat_completion(
        messages=[
            {"role": "system", "content": "你是专业的投资分析师，善于综合多维度数据给出投资建议。"},
            {"role": "user", "content": prompt}
        ],
        model="qwen3:30b",
        temperature=0.6,
        max_tokens=12800
    )
    
    analysis = response.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    # 3. 显示分析结果
    print("="*70)
    print("📋 第3步: 分析结果\n")
    
    try:
        result = json.loads(analysis)
        print(f"股票: {result.get('symbol', symbol)}")
        print(f"观点: {result.get('stance', 'N/A')}")
        print(f"信心: {result.get('confidence', 0):.0%}")
        print(f"\n分析:")
        print(f"{result.get('rationale', 'N/A')}")
        print(f"\n优势:")
        for s in result.get('key_strengths', []):
            print(f"  • {s}")
        print(f"\n风险:")
        for r in result.get('key_risks', []):
            print(f"  • {r}")
        print(f"\n技术信号: {result.get('technical_signal', 'N/A')}")
    except:
        print(analysis)
    
    print("\n" + "="*70)
    
    return collected_data, analysis


if __name__ == "__main__":
    print("\n" + "🎯"*35)
    print("Tool Calling 投资分析演示")
    print("🎯"*35)
    
    try:
        # 演示: TSLA 分析
        data, analysis = demo_manual_tool_analysis("TSLA")
        
        print(f"""
        
💡 演示总结：
1. ✅ 使用5个工具收集了全方位数据
2. ✅ 数据总量: {sum(len(str(v)) for v in data.values()):,} 字符
3. ✅ LLM 基于真实数据生成投资建议
4. ✅ 输出结构化 JSON 格式分析

🔧 使用的工具：
  - get_stock_data_tool (价格)
  - get_fundamentals_tool (基本面)
  - get_technical_indicators_tool (技术指标)
  - get_balance_sheet_tool (财报)
  - get_news_tool (新闻)

🚀 下一步：
  - 集成到 LangGraph 自动化工作流
  - Agent 自主决定调用哪些工具
  - 多轮对话式数据收集
        """)
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
