"""
测试 Ollama 本地模型集成
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from meta_agent.utils.llm_provider import SimpleLLMProvider, reset_llm_provider, get_llm_provider


def test_ollama_connection():
    """测试 Ollama 连接"""
    print("=" * 70)
    print("测试 Ollama 连接")
    print("=" * 70)
    
    # 重置全局提供者
    reset_llm_provider()
    
    # 创建 Ollama 提供者
    provider = SimpleLLMProvider(provider="ollama")
    
    # 简单测试
    messages = [
        {"role": "system", "content": "你是一个投资分析专家。"},
        {"role": "user", "content": "请用一句话介绍价值投资。"}
    ]
    
    print("\n发送测试请求...")
    response = provider.chat_completion(
        messages=messages,
        model="qwen3:30b",
        temperature=0.7,
        max_tokens=100
    )
    
    content = response["choices"][0]["message"]["content"]
    print(f"\n✓ Ollama 响应:\n{content}\n")
    
    return True


def test_agent_with_ollama():
    """测试 Agent 使用 Ollama"""
    print("\n" + "=" * 70)
    print("测试 Agent 使用 Ollama")
    print("=" * 70)
    
    from meta_agent.core.state import create_initial_state
    from meta_agent.agents.master_agents import BuffettAgent
    
    # 重置提供者以使用 Ollama
    reset_llm_provider()
    get_llm_provider(provider="ollama")
    
    # 创建巴菲特 Agent
    buffett = BuffettAgent()
    
    # 创建测试状态
    state = create_initial_state(
        symbol="AAPL",
        market_data={
            "price": 150.0,
            "52w_high": 180.0,
            "52w_low": 120.0
        },
        fundamental_data={
            "pe_ratio": 25.0,
            "roe": 0.30,
            "debt_ratio": 0.3,
            "free_cash_flow": 95_000_000_000,
            "industry": "Technology",
            "name": "Apple Inc."
        }
    )
    
    print(f"\n测试 {buffett.name} 分析 {state['symbol']}...")
    print(f"模型: {buffett.model}")
    print(f"温度: {buffett.temperature}")
    
    # 调用分析（会调用 Ollama）
    analysis = buffett.analyze(state)
    
    print(f"\n✓ 分析完成:")
    print(f"响应: {analysis.get('raw_response', '')[:200]}...")
    
    return True


def test_full_system_with_ollama():
    """测试完整系统使用 Ollama"""
    print("\n" + "=" * 70)
    print("测试完整系统使用 Ollama")
    print("=" * 70)
    
    from meta_agent.core.state import create_initial_state
    from meta_agent.agents.belief_agent import BeliefAgent
    from meta_agent.agents.master_agents import BuffettAgent
    from meta_agent.agents.meta_agent import MetaCognitiveAgent
    
    # 重置提供者
    reset_llm_provider()
    get_llm_provider(provider="ollama")
    
    # 创建 Agents
    belief_agent = BeliefAgent()
    buffett = BuffettAgent()
    meta_agent = MetaCognitiveAgent()
    
    # 创建状态
    state = create_initial_state(
        symbol="TSLA",
        market_data={"price": 250.0},
        fundamental_data={
            "pe_ratio": 60.0,
            "roe": 0.15,
            "industry": "Automotive"
        }
    )
    
    print(f"\n分析 {state['symbol']}...\n")
    
    # 1. 三观系统分析
    print("1. 三观系统分析...")
    belief_analysis = belief_agent.analyze(state)
    print(f"   通过筛选: {belief_analysis.get('pass_filter', False)}")
    print(f"   匹配度: {belief_analysis.get('alignment_score', 0):.2%}")
    
    # 2. 巴菲特分析
    print("\n2. 巴菲特分析...")
    buffett_analysis = buffett.analyze(state)
    print(f"   响应预览: {str(buffett_analysis.get('raw_response', ''))[:150]}...")
    
    # 3. 元认知分析
    print("\n3. 元认知分析...")
    state['master_opinions'] = [
        {
            "master_name": "巴菲特",
            "stance": "观望",
            "confidence": 0.6,
            "rationale": "PE 过高",
            "key_factors": ["高估值"]
        }
    ]
    
    should_debate, reason = meta_agent.should_initiate_debate(state)
    print(f"   是否需要辩论: {should_debate}")
    print(f"   原因: {reason}")
    
    print("\n✓ 完整系统测试通过！")
    
    return True


if __name__ == "__main__":
    print("\n" + "#" * 70)
    print("# Ollama 本地模型集成测试")
    print("#" * 70 + "\n")
    
    try:
        # 测试 1: 连接
        if test_ollama_connection():
            print("✅ Ollama 连接测试通过\n")
        
        # 测试 2: Agent
        if test_agent_with_ollama():
            print("✅ Agent 集成测试通过\n")
        
        # 测试 3: 完整系统
        if test_full_system_with_ollama():
            print("✅ 完整系统测试通过\n")
        
        print("\n" + "=" * 70)
        print("🎉 所有测试通过！Ollama 集成成功！")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
