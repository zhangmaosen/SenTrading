"""
真实 LLM 分析演示 - 使用 Ollama qwen3:30b
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from meta_agent.utils.llm_provider import reset_llm_provider, get_llm_provider
from meta_agent.core.state import create_initial_state
from meta_agent.agents.master_agents import BuffettAgent, LynchAgent, SorosAgent


def demo_real_llm_analysis():
    """演示真实的 LLM 分析"""
    print("\n" + "=" * 70)
    print("真实 LLM 分析演示 - Ollama qwen3:30b")
    print("=" * 70 + "\n")
    
    # 初始化 Ollama
    reset_llm_provider()
    get_llm_provider(provider="ollama")
    
    # 创建三位大师
    buffett = BuffettAgent()
    lynch = LynchAgent()
    soros = SorosAgent()
    
    # 准备测试数据 - 特斯拉
    state = create_initial_state(
        symbol="TSLA",
        market_data={
            "price": 242.84,
            "52w_high": 299.29,
            "52w_low": 138.80,
            "volume": 89_456_200,
            "price_change_pct": 0.032
        },
        fundamental_data={
            "pe_ratio": 76.5,
            "roe": 0.19,
            "debt_ratio": 0.15,
            "free_cash_flow": 2_260_000_000,
            "revenue_growth": 0.47,
            "earnings_growth": 0.89,
            "market_cap": 770_000_000_000,
            "industry": "Automotive & Energy",
            "name": "Tesla Inc."
        }
    )
    
    print(f"📊 分析标的: {state['symbol']} - {state['fundamental_data']['name']}")
    print(f"当前价格: ${state['market_data']['price']}")
    print(f"PE 比率: {state['fundamental_data']['pe_ratio']}")
    print(f"ROE: {state['fundamental_data']['roe']:.1%}")
    print(f"收入增长: {state['fundamental_data']['revenue_growth']:.1%}")
    print()
    
    # 巴菲特分析
    print("─" * 70)
    print("1️⃣ 巴菲特的分析")
    print("─" * 70)
    print("正在调用 Ollama qwen3:30b...")
    
    buffett_result = buffett.analyze(state)
    print(f"\n观点: {buffett_result.get('stance', 'N/A')}")
    print(f"信心: {buffett_result.get('confidence', 0):.0%}")
    print(f"理由: {buffett_result.get('rationale', '无分析')}\n")
    
    # 彼得林奇分析
    print("─" * 70)
    print("2️⃣ 彼得·林奇的分析")
    print("─" * 70)
    print("正在调用 Ollama qwen3:30b...")
    
    lynch_result = lynch.analyze(state)
    print(f"\n观点: {lynch_result.get('stance', 'N/A')}")
    print(f"信心: {lynch_result.get('confidence', 0):.0%}")
    print(f"理由: {lynch_result.get('rationale', '无分析')}\n")
    
    # 索罗斯分析
    print("─" * 70)
    print("3️⃣ 索罗斯的分析")
    print("─" * 70)
    print("正在调用 Ollama qwen3:30b...")
    
    soros_result = soros.analyze(state)
    print(f"\n观点: {soros_result.get('stance', 'N/A')}")
    print(f"信心: {soros_result.get('confidence', 0):.0%}")
    print(f"理由: {soros_result.get('rationale', '无分析')}\n")
    
    print("=" * 70)
    print("✅ 真实 LLM 分析演示完成！")
    print("=" * 70)
    print("""
🎯 演示说明：
- 所有分析都由 Ollama qwen3:30b 本地模型生成
- 三位大师使用不同的温度参数（0.6/0.7/0.8）
- 每位大师都有自己独特的投资哲学提示词
- 这是真实的 AI 投资分析，非模拟数据

💡 下一步建议：
1. 收集更多真实市场数据
2. 实现完整的辩论流程
3. 添加回测验证机制
4. 实现 GRPO 学习系统
    """)


if __name__ == "__main__":
    try:
        demo_real_llm_analysis()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
