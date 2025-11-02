"""
Meta-Cognitive Investment Agent - 完整系统演示
展示多 agent 辩论式决策流程
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from meta_agent.core.state import create_initial_state
from meta_agent.agents.belief_agent import BeliefAgent
from meta_agent.agents.master_agents import BuffettAgent, LynchAgent, SorosAgent
from meta_agent.agents.emotion_agent import EmotionAgent
from meta_agent.agents.meta_agent import MetaCognitiveAgent
from meta_agent.core.debate import DebateEngine


def create_meta_cognitive_system():
    """
    创建完整的元认知投资决策系统
    
    Returns:
        {
            'belief_agent': BeliefAgent,
            'masters': {
                'buffett': BuffettAgent,
                'lynch': LynchAgent,
                'soros': SorosAgent
            },
            'emotion_agent': EmotionAgent,
            'meta_agent': MetaCognitiveAgent,
            'debate_engine': DebateEngine
        }
    """
    print("🧠 初始化元认知投资决策系统...")
    print("=" * 70)
    
    # 1. 创建三观系统
    print("\n1️⃣ 创建三观系统...")
    beliefs_config = {
        "value_orientation": "价值投资",
        "risk_tolerance": 0.3,
        "time_horizon": "长线",
        "ethical_filters": ["不投烟草", "不投军工"],
        "investment_philosophy": "寻找被低估的优质企业，耐心等待价值回归"
    }
    belief_agent = BeliefAgent(beliefs_config=beliefs_config)
    print(f"   ✓ {belief_agent.name} - 风险容忍度: {belief_agent.beliefs.risk_tolerance}")
    
    # 2. 创建三位大师
    print("\n2️⃣ 创建投资大师团队...")
    buffett = BuffettAgent()
    lynch = LynchAgent()
    soros = SorosAgent()
    
    masters = {
        'buffett': buffett,
        'lynch': lynch,
        'soros': soros
    }
    
    for name, master in masters.items():
        print(f"   ✓ {master.name}")
    
    # 3. 创建情绪与偏见系统
    print("\n3️⃣ 创建情绪与偏见系统...")
    emotion_agent = EmotionAgent()
    print(f"   ✓ {emotion_agent.name}")
    
    # 4. 创建元认知监督者
    print("\n4️⃣ 创建元认知监督者...")
    meta_agent = MetaCognitiveAgent()
    print(f"   ✓ {meta_agent.name}")
    
    # 5. 创建辩论引擎
    print("\n5️⃣ 创建辩论引擎...")
    all_agents = [
        belief_agent,
        buffett,
        lynch,
        soros,
        emotion_agent
    ]
    
    debate_engine = DebateEngine(
        agents=all_agents,
        meta_agent=meta_agent,
        max_rounds=3
    )
    print(f"   ✓ 辩论引擎已配置")
    print(f"   参与者: {[a.name for a in all_agents]}")
    
    print("\n" + "=" * 70)
    print("✅ 系统初始化完成\n")
    
    return {
        'belief_agent': belief_agent,
        'masters': masters,
        'emotion_agent': emotion_agent,
        'meta_agent': meta_agent,
        'debate_engine': debate_engine
    }


def run_investment_decision_demo(symbol: str = "AAPL"):
    """
    运行完整的投资决策流程演示
    
    Args:
        symbol: 股票代码
    """
    print(f"\n{'#' * 70}")
    print(f"# 元认知投资决策系统 - {symbol} 分析演示")
    print(f"{'#' * 70}\n")
    
    # 创建系统
    system = create_meta_cognitive_system()
    
    # 准备测试数据
    print(f"\n📊 准备 {symbol} 的市场数据...")
    state = create_initial_state(
        symbol=symbol,
        market_data={
            "price": 150.0,
            "52w_high": 180.0,
            "52w_low": 120.0,
            "volume": 50_000_000,
            "price_change_pct": 0.02,
            "entry_price": 145.0
        },
        fundamental_data={
            "pe_ratio": 25.0,
            "roe": 0.30,
            "debt_ratio": 0.3,
            "free_cash_flow": 95_000_000_000,
            "revenue_growth": 0.12,
            "earnings_growth": 0.15,
            "market_cap": 2_500_000_000_000,
            "industry": "Technology",
            "name": "Apple Inc."
        },
        beliefs_config={
            "value_orientation": "价值投资",
            "risk_tolerance": 0.3,
            "time_horizon": "长线"
        },
        optimization_config={
            'objectives': {
                'return': {'weight': 0.4, 'target': 'maximize'},
                'sharpe_ratio': {'weight': 0.3, 'target': 'maximize'},
                'max_drawdown': {'weight': 0.2, 'target': 'minimize'},
                'volatility': {'weight': 0.1, 'target': 'minimize'}
            }
        }
    )
    
    # 添加新闻情绪数据
    state['news_sentiment'] = {
        'sentiment_score': 65,
        'recent_headlines': [
            "Apple 发布新产品",
            "iPhone 销量超预期",
            "服务收入增长强劲"
        ]
    }
    
    # 添加技术指标
    state['technical_indicators'] = {
        'volatility': 0.25,
        'advance_decline_ratio': 0.6,
        'rsi': 55
    }
    
    print("   ✓ 数据准备完成\n")
    
    # ========================================================================
    # 阶段 1: 各 Agent 独立分析
    # ========================================================================
    print(f"\n{'=' * 70}")
    print("阶段 1: 各 Agent 独立分析")
    print(f"{'=' * 70}\n")
    
    # 三观系统分析
    print(f"{'─' * 70}")
    print("1. 三观系统分析")
    print(f"{'─' * 70}")
    belief_analysis = system['belief_agent'].analyze(state)
    print(f"通过筛选: {belief_analysis.get('pass_filter', False)}")
    print(f"匹配度: {belief_analysis.get('alignment_score', 0):.2%}")
    print(f"建议: {', '.join(belief_analysis.get('recommendations', []))}\n")
    
    # 模拟各大师的观点（实际会调用 LLM）
    print(f"{'─' * 70}")
    print("2. 投资大师观点（模拟）")
    print(f"{'─' * 70}")
    
    # 模拟观点（避免调用 OpenAI API）
    state['master_opinions'] = [
        {
            "master_name": "巴菲特",
            "stance": "买入",
            "confidence": 0.75,
            "rationale": "Apple 拥有强大的品牌护城河，ROE 高达 30%，现金流充沛，估值合理",
            "key_factors": ["ROE > 15%", "品牌护城河", "现金流充沛", "负债率低"],
            "moat_score": 9,
            "valuation_score": 7
        },
        {
            "master_name": "彼得·林奇",
            "stance": "观望",
            "confidence": 0.60,
            "rationale": "虽然是优质企业，但 PEG 略高于 1.5，增长率 15% 配不上 25 倍 PE",
            "key_factors": ["PEG > 1.5", "成长放缓", "估值不便宜"],
            "peg_ratio": 1.67,
            "growth_score": 6,
            "category": "稳定成长股",
            "ten_bagger_potential": 0.3
        },
        {
            "master_name": "索罗斯",
            "stance": "卖出",
            "confidence": 0.65,
            "rationale": "市场情绪过于乐观，技术股存在泡沫风险，可能临近拐点",
            "key_factors": ["市场情绪贪婪", "估值偏高", "宏观利率风险"],
            "reflexivity_analysis": "市场对科技股的乐观预期推高估值，但基本面增长未能跟上",
            "sentiment_vs_fundamentals": "乐观偏离",
            "trend_strength": 6,
            "inflection_point_risk": 0.7
        }
    ]
    
    for op in state['master_opinions']:
        print(f"\n{op['master_name']}:")
        print(f"  立场: {op['stance']} (信心: {op['confidence']:.0%})")
        print(f"  推理: {op['rationale']}")
        print(f"  关键因素: {', '.join(op['key_factors'])}")
    
    # 情绪分析
    print(f"\n{'─' * 70}")
    print("3. 情绪与偏见分析")
    print(f"{'─' * 70}")
    emotion_analysis = system['emotion_agent'].analyze(state)
    print(f"市场情绪: {emotion_analysis['market_sentiment']}")
    print(f"恐慌贪婪指数: {emotion_analysis['fear_greed_index']:.1f}")
    print(f"检测到的偏见: {', '.join(emotion_analysis['active_biases']) if emotion_analysis['active_biases'] else '无'}")
    if emotion_analysis['bias_warnings']:
        print(f"警告:")
        for warning in emotion_analysis['bias_warnings']:
            print(f"  ⚠️ {warning}")
    
    # ========================================================================
    # 阶段 2: 元认知分析
    # ========================================================================
    print(f"\n{'=' * 70}")
    print("阶段 2: 元认知分析")
    print(f"{'=' * 70}\n")
    
    meta_analysis = system['meta_agent'].analyze(state)
    print(f"思维维度: {meta_analysis['thinking_mode_dimension']} 阶")
    print(f"共识质量: {meta_analysis['consensus_quality']:.2%}")
    print(f"检测到的谬误: {', '.join(meta_analysis['detected_fallacies']) if meta_analysis['detected_fallacies'] else '无'}")
    print(f"检测到的偏见: {', '.join(meta_analysis['detected_biases']) if meta_analysis['detected_biases'] else '无'}")
    print(f"二阶思维警告: {', '.join(meta_analysis['second_order_alerts']) if meta_analysis['second_order_alerts'] else '无'}")
    print(f"建议: {meta_analysis['recommendation']}")
    print(f"推理: {meta_analysis['reasoning']}")
    
    # 判断是否需要辩论
    should_debate, reason = system['meta_agent'].should_initiate_debate(state)
    
    print(f"\n是否需要辩论: {'是' if should_debate else '否'}")
    print(f"原因: {reason}")
    
    # ========================================================================
    # 阶段 3: 辩论（如果需要）
    # ========================================================================
    if should_debate:
        print(f"\n{'=' * 70}")
        print("阶段 3: 辩论式协商")
        print(f"{'=' * 70}\n")
        
        # 运行辩论（简化版，不调用 LLM）
        print("📢 检测到观点分歧，启动辩论流程...\n")
        
        print("Round 1: 各方独立陈述观点")
        print("  （已在阶段 1 完成）\n")
        
        print("Round 2: 针对冲突论证")
        print(f"  冲突: {reason}")
        print("  （实际会调用各 agent 的 argue() 方法）\n")
        
        print("Round 3: 基于元认知调整立场")
        print("  （实际会调用各 agent 的 update_stance() 方法）\n")
        
        consensus_reached = meta_analysis['consensus_quality'] >= 0.7
    else:
        consensus_reached = True
    
    # ========================================================================
    # 阶段 4: 最终决策
    # ========================================================================
    print(f"\n{'=' * 70}")
    print("阶段 4: 最终决策")
    print(f"{'=' * 70}\n")
    
    if consensus_reached:
        print("✅ 达成共识\n")
        
        # 综合各方观点做出决策
        stances = [op['stance'] for op in state['master_opinions']]
        confidences = [op['confidence'] for op in state['master_opinions']]
        
        stance_map = {"强烈买入": 2, "买入": 1, "观望": 0, "卖出": -1, "强烈卖出": -2}
        stance_values = [stance_map.get(s, 0) for s in stances]
        
        # 加权平均（按信心度加权）
        weighted_stance = sum(sv * c for sv, c in zip(stance_values, confidences)) / sum(confidences)
        avg_confidence = sum(confidences) / len(confidences)
        
        # 确定最终行动
        if weighted_stance > 0.5:
            final_action = "buy"
            final_stance = "买入"
        elif weighted_stance < -0.5:
            final_action = "sell"
            final_stance = "卖出"
        else:
            final_action = "watch"
            final_stance = "观望（加入观察清单）"
        
        state['final_decision'] = {
            "action": final_action,
            "stance": final_stance,
            "confidence": avg_confidence,
            "weighted_score": weighted_stance
        }
        state['decision_confidence'] = avg_confidence
        state['action'] = final_action
        
        print(f"📋 最终决策:")
        print(f"  行动: {final_stance}")
        print(f"  信心度: {avg_confidence:.0%}")
        print(f"  加权评分: {weighted_stance:.2f}")
        
        if final_action == "watch":
            print(f"\n📌 加入观察清单:")
            print(f"  目标价格: ${state['market_data']['price'] * 0.9:.2f} (当前价格 ${state['market_data']['price']})")
            print(f"  理由: 优质标的但估值略高，等待更好买入时机")
            print(f"  耐心等待: 24 个月")
    else:
        print("⚠️ 未达成充分共识，建议继续观察\n")
        state['final_decision'] = {
            "action": "hold",
            "stance": "暂不行动",
            "confidence": 0.5
        }
    
    # ========================================================================
    # 总结
    # ========================================================================
    print(f"\n{'=' * 70}")
    print("🎯 决策流程总结")
    print(f"{'=' * 70}\n")
    
    print(f"标的: {symbol}")
    print(f"三观筛选: {'✓ 通过' if belief_analysis.get('pass_filter', False) else '✗ 未通过'}")
    print(f"大师观点: {len(state['master_opinions'])} 位大师参与分析")
    print(f"  - 买入倾向: {sum(1 for op in state['master_opinions'] if '买入' in op['stance'])} 位")
    print(f"  - 卖出倾向: {sum(1 for op in state['master_opinions'] if '卖出' in op['stance'])} 位")
    print(f"  - 观望: {sum(1 for op in state['master_opinions'] if op['stance'] == '观望')} 位")
    print(f"市场情绪: {emotion_analysis['market_sentiment']}")
    print(f"共识质量: {meta_analysis['consensus_quality']:.2%}")
    print(f"最终决策: {state['final_decision']['stance']} (信心度: {state['final_decision']['confidence']:.0%})")
    
    print(f"\n{'=' * 70}")
    print("✅ 分析完成")
    print(f"{'=' * 70}\n")
    
    return state


if __name__ == "__main__":
    # 运行演示
    final_state = run_investment_decision_demo("AAPL")
    
    print("\n" + "=" * 70)
    print("🎉 元认知投资决策系统演示完成！")
    print("=" * 70)
    print("""
下一步：
1. 配置 OpenAI API Key 以启用真实 LLM 分析
2. 实现 GRPO 学习系统（meta_agent/learning/）
3. 集成真实市场数据源
4. 实现 LangGraph 工作流编排
5. 添加回测引擎验证决策质量
6. 实现教训库的持久化存储
    """)
