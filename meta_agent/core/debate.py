"""
Meta-Cognitive Investment Agent - Debate Engine
辩论式协商引擎：协调多 agent 达成共识
"""

from typing import Dict, List, Tuple
from meta_agent.core.state import InvestmentState, DebateRound
from meta_agent.agents.base_agent import BaseAgent
import json


class DebateEngine:
    """
    辩论引擎
    
    流程：
    Round 1: 各 agent 独立表达观点
    → 检测冲突
    → Round 2: 针对冲突进行论证
    → 元认知分析
    → Round 3: 基于元认知调整立场
    → 评估共识
    """
    
    def __init__(
        self,
        agents: List[BaseAgent],
        meta_agent: BaseAgent,
        max_rounds: int = 3
    ):
        """
        初始化辩论引擎
        
        Args:
            agents: 参与辩论的 agent 列表
            meta_agent: 元认知 agent
            max_rounds: 最大辩论轮次
        """
        self.agents = agents
        self.meta_agent = meta_agent
        self.max_rounds = max_rounds
    
    def run_debate(self, state: InvestmentState) -> Tuple[InvestmentState, bool]:
        """
        运行完整辩论流程
        
        Args:
            state: 当前投资状态
        
        Returns:
            (updated_state, consensus_reached)
        """
        print(f"\n{'='*60}")
        print(f"🎯 启动辩论引擎 - {state['symbol']}")
        print(f"{'='*60}\n")
        
        # Round 1: 独立表达观点
        state = self._round_1_express_views(state)
        
        # 检测冲突
        conflicts = self._detect_conflicts(state)
        
        if not conflicts:
            print("✓ 无明显冲突，跳过辩论")
            return state, True
        
        print(f"\n检测到 {len(conflicts)} 个冲突：")
        for i, conflict in enumerate(conflicts, 1):
            print(f"  {i}. {conflict['description']}")
        
        # Round 2: 针对冲突论证
        state = self._round_2_argumentation(state, conflicts)
        
        # 元认知分析
        meta_analysis = self.meta_agent.analyze(state)
        state['meta_analysis'] = meta_analysis
        
        print(f"\n元认知分析：")
        print(f"  共识质量: {meta_analysis['consensus_quality']:.2%}")
        print(f"  建议: {meta_analysis['recommendation']}")
        
        # Round 3: 调整立场
        if meta_analysis['recommendation'] in ['debate', 'rethink']:
            state = self._round_3_adjust_stance(state, meta_analysis)
        
        # 评估最终共识
        consensus_reached = self._evaluate_final_consensus(state)
        
        # 记录辩论历史
        state['consensus_attempts'] += 1
        
        print(f"\n{'='*60}")
        print(f"{'✓' if consensus_reached else '✗'} 辩论结束 - {'达成共识' if consensus_reached else '未达成共识'}")
        print(f"{'='*60}\n")
        
        return state, consensus_reached
    
    # ========================================================================
    # Round 1: 独立表达观点
    # ========================================================================
    
    def _round_1_express_views(self, state: InvestmentState) -> InvestmentState:
        """
        Round 1: 各 agent 独立表达观点
        """
        print(f"\n{'─'*60}")
        print("Round 1: 独立表达观点")
        print(f"{'─'*60}\n")
        
        views = []
        
        for agent in self.agents:
            try:
                view = agent.express_view(state)
                views.append(view)
                print(f"{agent.name}:")
                print(f"{view}\n")
            except Exception as e:
                print(f"⚠️ {agent.name} 表达观点时出错: {e}")
        
        # 记录辩论轮次
        debate_round = {
            "round_number": 1,
            "topic": f"对 {state['symbol']} 的初步判断",
            "pro_arguments": [],
            "con_arguments": [],
            "neutral_insights": views,
            "resolution": None
        }
        
        state['debate_rounds'].append(debate_round)
        
        return state
    
    # ========================================================================
    # 检测冲突
    # ========================================================================
    
    def _detect_conflicts(self, state: InvestmentState) -> List[Dict]:
        """
        检测 agent 之间的冲突
        
        Returns:
            冲突列表，每个冲突包含：
            {
                "type": "stance/rationale/factor",
                "description": "冲突描述",
                "involved_agents": ["agent1", "agent2"],
                "details": {}
            }
        """
        conflicts = []
        opinions = state.get('master_opinions', [])
        
        if len(opinions) < 2:
            return conflicts
        
        # 冲突类型1：立场对立
        stance_conflict = self._detect_stance_conflict(opinions)
        if stance_conflict:
            conflicts.append(stance_conflict)
        
        # 冲突类型2：推理矛盾
        rationale_conflicts = self._detect_rationale_conflicts(opinions)
        conflicts.extend(rationale_conflicts)
        
        # 冲突类型3：关键因素分歧
        factor_conflicts = self._detect_factor_conflicts(opinions)
        conflicts.extend(factor_conflicts)
        
        return conflicts
    
    def _detect_stance_conflict(self, opinions: List[Dict]) -> Dict:
        """检测立场冲突"""
        stance_map = {
            "强烈买入": 2,
            "买入": 1,
            "观望": 0,
            "卖出": -1,
            "强烈卖出": -2
        }
        
        stances = [(op.get('master_name', ''), stance_map.get(op.get('stance', '观望'), 0)) for op in opinions]
        
        # 检查是否有对立立场（正负号相反）
        max_stance = max(s[1] for s in stances)
        min_stance = min(s[1] for s in stances)
        
        if max_stance > 0 and min_stance < 0:
            pro_agents = [s[0] for s in stances if s[1] > 0]
            con_agents = [s[0] for s in stances if s[1] < 0]
            
            return {
                "type": "stance",
                "description": f"{', '.join(pro_agents)} 倾向买入，而 {', '.join(con_agents)} 倾向卖出",
                "involved_agents": pro_agents + con_agents,
                "details": {
                    "pro": pro_agents,
                    "con": con_agents,
                    "max_stance": max_stance,
                    "min_stance": min_stance
                }
            }
        
        return None
    
    def _detect_rationale_conflicts(self, opinions: List[Dict]) -> List[Dict]:
        """检测推理矛盾"""
        conflicts = []
        
        # 简化版：检查关键词矛盾
        # 实际应使用 LLM 进行语义分析
        
        for i, op1 in enumerate(opinions):
            for op2 in opinions[i+1:]:
                rationale1 = op1.get('rationale', '').lower()
                rationale2 = op2.get('rationale', '').lower()
                
                # 检测矛盾关键词对
                contradictions = [
                    ('高估', '低估'),
                    ('优秀', '糟糕'),
                    ('强劲', '疲弱'),
                    ('看好', '看空')
                ]
                
                for word1, word2 in contradictions:
                    if word1 in rationale1 and word2 in rationale2:
                        conflicts.append({
                            "type": "rationale",
                            "description": f"{op1['master_name']} 和 {op2['master_name']} 对同一因素有相反判断",
                            "involved_agents": [op1['master_name'], op2['master_name']],
                            "details": {
                                "contradiction": (word1, word2)
                            }
                        })
        
        return conflicts
    
    def _detect_factor_conflicts(self, opinions: List[Dict]) -> List[Dict]:
        """检测关键因素分歧"""
        conflicts = []
        
        # 提取所有关键因素
        all_factors = {}
        for op in opinions:
            agent = op.get('master_name', '')
            factors = op.get('key_factors', [])
            all_factors[agent] = factors
        
        # 检查因素的重叠和缺失
        if len(all_factors) >= 2:
            agents = list(all_factors.keys())
            for i, agent1 in enumerate(agents):
                for agent2 in agents[i+1:]:
                    factors1 = set(all_factors[agent1])
                    factors2 = set(all_factors[agent2])
                    
                    # 如果两个 agent 关注的因素完全不同
                    if factors1 and factors2 and not factors1.intersection(factors2):
                        conflicts.append({
                            "type": "factor",
                            "description": f"{agent1} 和 {agent2} 关注的因素完全不同",
                            "involved_agents": [agent1, agent2],
                            "details": {
                                "factors1": list(factors1),
                                "factors2": list(factors2)
                            }
                        })
        
        return conflicts
    
    # ========================================================================
    # Round 2: 论证
    # ========================================================================
    
    def _round_2_argumentation(
        self,
        state: InvestmentState,
        conflicts: List[Dict]
    ) -> InvestmentState:
        """
        Round 2: 针对冲突进行论证
        """
        print(f"\n{'─'*60}")
        print("Round 2: 针对冲突论证")
        print(f"{'─'*60}\n")
        
        pro_arguments = []
        con_arguments = []
        
        for conflict in conflicts:
            print(f"冲突: {conflict['description']}\n")
            
            involved_agents = conflict['involved_agents']
            
            for agent in self.agents:
                if agent.name in involved_agents:
                    try:
                        argument = agent.argue(conflict, state)
                        
                        # 根据立场分类
                        stance = self._get_agent_stance(agent.name, state)
                        if stance in ["强烈买入", "买入"]:
                            pro_arguments.append(f"{agent.name}: {argument}")
                        elif stance in ["卖出", "强烈卖出"]:
                            con_arguments.append(f"{agent.name}: {argument}")
                        
                        print(f"{agent.name} 的论证:")
                        print(f"{argument}\n")
                    except Exception as e:
                        print(f"⚠️ {agent.name} 论证时出错: {e}")
        
        # 记录辩论轮次
        debate_round = {
            "round_number": 2,
            "topic": "冲突论证",
            "pro_arguments": pro_arguments,
            "con_arguments": con_arguments,
            "neutral_insights": [],
            "resolution": None
        }
        
        state['debate_rounds'].append(debate_round)
        
        return state
    
    def _get_agent_stance(self, agent_name: str, state: InvestmentState) -> str:
        """获取 agent 的立场"""
        for op in state.get('master_opinions', []):
            if op.get('master_name') == agent_name:
                return op.get('stance', '观望')
        return '观望'
    
    # ========================================================================
    # Round 3: 调整立场
    # ========================================================================
    
    def _round_3_adjust_stance(
        self,
        state: InvestmentState,
        meta_analysis: Dict
    ) -> InvestmentState:
        """
        Round 3: 基于元认知分析调整立场
        """
        print(f"\n{'─'*60}")
        print("Round 3: 基于元认知调整立场")
        print(f"{'─'*60}\n")
        
        adjusted_opinions = []
        
        for agent in self.agents:
            try:
                adjusted = agent.update_stance(meta_analysis, state)
                adjusted_opinions.append(adjusted)
                
                print(f"{agent.name} 的调整:")
                print(f"{json.dumps(adjusted, ensure_ascii=False, indent=2)}\n")
            except Exception as e:
                print(f"⚠️ {agent.name} 调整立场时出错: {e}")
        
        # 更新 master_opinions（实际应该解析 adjusted 并更新）
        # 这里简化处理
        
        # 记录辩论轮次
        debate_round = {
            "round_number": 3,
            "topic": "立场调整",
            "pro_arguments": [],
            "con_arguments": [],
            "neutral_insights": [json.dumps(a, ensure_ascii=False) for a in adjusted_opinions],
            "resolution": None
        }
        
        state['debate_rounds'].append(debate_round)
        
        return state
    
    # ========================================================================
    # 评估共识
    # ========================================================================
    
    def _evaluate_final_consensus(self, state: InvestmentState) -> bool:
        """
        评估最终是否达成共识
        
        Returns:
            True if consensus reached
        """
        meta_analysis = state.get('meta_analysis', {})
        consensus_quality = meta_analysis.get('consensus_quality', 0.0)
        
        # 共识阈值：0.7
        consensus_threshold = 0.7
        
        if consensus_quality >= consensus_threshold:
            print(f"✓ 达成共识 (质量: {consensus_quality:.2%})")
            
            # 记录决议
            final_round = state['debate_rounds'][-1] if state['debate_rounds'] else {}
            final_round['resolution'] = f"达成共识 (质量: {consensus_quality:.2%})"
            
            return True
        else:
            print(f"✗ 未达成共识 (质量: {consensus_quality:.2%} < {consensus_threshold:.2%})")
            
            # 检查是否超过最大轮次
            if state['consensus_attempts'] >= self.max_rounds:
                print(f"⚠️ 达到最大辩论轮次 ({self.max_rounds})，强制结束")
                final_round = state['debate_rounds'][-1] if state['debate_rounds'] else {}
                final_round['resolution'] = f"未达成共识，多数意见为准"
                return True  # 强制结束
            
            return False


if __name__ == "__main__":
    # 测试辩论引擎
    from meta_agent.core.state import create_initial_state
    from meta_agent.agents.belief_agent import BeliefAgent
    from meta_agent.agents.master_agents import create_all_masters
    from meta_agent.agents.emotion_agent import EmotionAgent
    from meta_agent.agents.meta_agent import MetaCognitiveAgent
    
    # 创建 agents
    belief_agent = BeliefAgent()
    masters = create_all_masters()
    emotion_agent = EmotionAgent()
    meta_agent = MetaCognitiveAgent()
    
    all_agents = [
        belief_agent,
        masters['buffett'],
        masters['lynch'],
        masters['soros'],
        emotion_agent
    ]
    
    # 创建辩论引擎
    engine = DebateEngine(
        agents=all_agents,
        meta_agent=meta_agent,
        max_rounds=3
    )
    
    # 创建测试状态
    state = create_initial_state(
        symbol="AAPL",
        market_data={"price": 150.0},
        fundamental_data={"pe_ratio": 25.0}
    )
    
    # 添加测试观点（模拟对立）
    state['master_opinions'] = [
        {
            "master_name": "巴菲特",
            "stance": "买入",
            "confidence": 0.8,
            "rationale": "估值低估，护城河宽",
            "key_factors": ["ROE高", "负债低"]
        },
        {
            "master_name": "索罗斯",
            "stance": "卖出",
            "confidence": 0.7,
            "rationale": "市场情绪过热，存在拐点风险",
            "key_factors": ["趋势衰竭", "宏观风险"]
        }
    ]
    
    print("✓ DebateEngine 创建成功")
    print(f"参与辩论的 agents: {[a.name for a in all_agents]}")
    
    # 运行辩论（需要配置 OpenAI）
    # final_state, consensus = engine.run_debate(state)
    # print(f"最终共识: {consensus}")
