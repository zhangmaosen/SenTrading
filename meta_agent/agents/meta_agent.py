"""
Meta-Cognitive Investment Agent - Meta-Cognitive Agent
元认知 Agent：监督思维过程，检测谬误，协调共识
"""

from typing import Dict, List, Tuple
from meta_agent.agents.base_agent import BaseAgent
from meta_agent.core.state import InvestmentState, MetaAnalysis
import json


class MetaCognitiveAgent(BaseAgent):
    """
    元认知 Agent
    
    职责：
    1. 监控各 agent 的思维过程（二阶思维）
    2. 检测逻辑谬误和认知偏见
    3. 评估共识质量
    4. 决定是否需要辩论或重新思考
    5. 检测思维变化的加速度
    """
    
    COMMON_FALLACIES = [
        "滑坡谬误",
        "虚假二分法",
        "诉诸权威",
        "以偏概全",
        "循环论证",
        "稻草人谬误",
        "后此谬误"  # Post hoc
    ]
    
    def __init__(self, model: str = "qwen3:30b", temperature: float = 0.3):
        # 元认知需要更强的模型和更低的温度
        super().__init__(name="元认知监督者", model=model, temperature=temperature)
        self.consensus_threshold = 0.7  # 共识质量阈值
    
    def analyze(self, state: InvestmentState) -> Dict:
        """
        元认知分析
        
        Returns:
            MetaAnalysis 的字典表示
        """
        # 1. 分析各 agent 的观点
        opinions = state.get('master_opinions', [])
        beliefs = state.get('beliefs', {})
        emotions = state.get('emotions', {})
        
        # 2. 检测谬误和偏见
        fallacies = self._detect_fallacies(opinions, state)
        biases = self._detect_meta_biases(opinions, emotions)
        
        # 3. 评估共识质量
        consensus_quality = self._evaluate_consensus(opinions)
        
        # 4. 二阶思维：检测思维变化的加速度
        second_order_alerts = self._check_second_order_changes(state)
        
        # 5. 生成推荐
        recommendation = self._generate_recommendation(
            consensus_quality,
            fallacies,
            biases,
            second_order_alerts
        )
        
        # 6. 推理过程
        reasoning = self._generate_meta_reasoning(
            opinions,
            consensus_quality,
            fallacies,
            biases,
            second_order_alerts
        )
        
        # 7. 评估当前思维维度
        thinking_dimension = self._evaluate_thinking_dimension(state)
        
        return {
            "thinking_mode_dimension": thinking_dimension,
            "detected_fallacies": fallacies,
            "detected_biases": biases,
            "consensus_quality": consensus_quality,
            "recommendation": recommendation,
            "second_order_alerts": second_order_alerts,
            "reasoning": reasoning
        }
    
    def express_view(self, state: InvestmentState) -> str:
        """表达元认知的观点"""
        analysis = self.analyze(state)
        
        view = f"""【元认知监督者】🧠

思维维度：{analysis['thinking_mode_dimension']} 阶

共识质量：{analysis['consensus_quality']:.2%}

检测到的谬误：
{chr(10).join(f"  • {f}" for f in analysis['detected_fallacies']) if analysis['detected_fallacies'] else "  ✓ 无明显逻辑谬误"}

检测到的偏见：
{chr(10).join(f"  • {b}" for b in analysis['detected_biases']) if analysis['detected_biases'] else "  ✓ 无明显认知偏见"}

二阶思维警告：
{chr(10).join(f"  ⚠️ {alert}" for alert in analysis['second_order_alerts']) if analysis['second_order_alerts'] else "  ✓ 思维过程稳定"}

建议：{analysis['recommendation']}

推理过程：
{analysis['reasoning']}
"""
        return view
    
    def argue(self, conflict: Dict, state: InvestmentState) -> str:
        """元认知不直接参与辩论，而是评估辩论质量"""
        return "元认知 agent 不直接参与辩论，而是监督辩论过程的质量。"
    
    def update_stance(self, meta_analysis: Dict, state: InvestmentState) -> Dict:
        """元认知 agent 自己不需要调整立场"""
        return {
            "action": "监督完成",
            "final_recommendation": meta_analysis.get('recommendation', 'proceed')
        }
    
    def should_initiate_debate(self, state: InvestmentState) -> Tuple[bool, str]:
        """
        判断是否需要启动辩论
        
        Returns:
            (should_debate, reason)
        """
        analysis = self.analyze(state)
        
        # 条件1：共识质量过低
        if analysis['consensus_quality'] < self.consensus_threshold:
            return True, f"共识质量过低 ({analysis['consensus_quality']:.2%})"
        
        # 条件2：检测到重大谬误
        if len(analysis['detected_fallacies']) > 2:
            return True, f"检测到多个逻辑谬误: {', '.join(analysis['detected_fallacies'][:2])}"
        
        # 条件3：二阶思维警告
        if len(analysis['second_order_alerts']) > 0:
            return True, f"思维过程异常: {analysis['second_order_alerts'][0]}"
        
        # 条件4：观点极端分化
        opinions = state.get('master_opinions', [])
        if self._check_extreme_divergence(opinions):
            return True, "观点极端分化，需要深入讨论"
        
        return False, "无需辩论"
    
    # ========================================================================
    # 内部辅助方法
    # ========================================================================
    
    def _detect_fallacies(self, opinions: List[Dict], state: InvestmentState) -> List[str]:
        """检测逻辑谬误"""
        fallacies = []
        
        # 使用 LLM 检测复杂谬误
        if len(opinions) == 0:
            return fallacies
        
        system_prompt = f"""你是逻辑谬误检测专家。

常见逻辑谬误：
{chr(10).join(f"- {f}" for f in self.COMMON_FALLACIES)}

请分析以下投资观点，识别其中可能的逻辑谬误。

输出格式（JSON）：
{{
    "fallacies": ["谬误1", "谬误2"],
    "explanations": {{"谬误1": "解释1", "谬误2": "解释2"}}
}}
"""
        
        opinions_text = json.dumps(opinions, ensure_ascii=False, indent=2)
        user_prompt = f"""观点列表：
{opinions_text}

请识别其中的逻辑谬误。
"""
        
        try:
            response = self.call_llm(system_prompt, user_prompt)
            result = json.loads(response)
            fallacies = result.get('fallacies', [])
        except Exception:
            # 简化版检测
            fallacies = self._simple_fallacy_detection(opinions)
        
        return fallacies
    
    def _simple_fallacy_detection(self, opinions: List[Dict]) -> List[str]:
        """简化版谬误检测（不依赖 LLM）"""
        fallacies = []
        
        # 检查循环论证
        rationales = [op.get('rationale', '') for op in opinions]
        for i, r1 in enumerate(rationales):
            for j, r2 in enumerate(rationales[i+1:], start=i+1):
                if r1 and r2 and r1.lower() == r2.lower():
                    fallacies.append("循环论证（不同 agent 使用相同推理）")
                    break
        
        # 检查诉诸权威
        for op in opinions:
            rationale = op.get('rationale', '').lower()
            if '大师' in rationale or '权威' in rationale or '专家说' in rationale:
                fallacies.append("诉诸权威")
                break
        
        return list(set(fallacies))
    
    def _detect_meta_biases(self, opinions: List[Dict], emotions: Dict) -> List[str]:
        """检测元级别的偏见（影响整体决策的偏见）"""
        biases = []
        
        # 检查过度一致（可能是群体思维）
        if len(opinions) >= 3:
            stances = [op.get('stance', '') for op in opinions]
            if len(set(stances)) == 1:
                biases.append("群体思维（所有 agent 观点完全一致）")
        
        # 检查情绪主导
        fear_greed = emotions.get('market_fear_greed_index', 50)
        if fear_greed > 85:
            biases.append("贪婪主导（市场情绪过度乐观）")
        elif fear_greed < 15:
            biases.append("恐慌主导（市场情绪过度悲观）")
        
        return biases
    
    def _evaluate_consensus(self, opinions: List[Dict]) -> float:
        """
        评估共识质量
        
        考虑因素：
        1. 立场一致性
        2. 信心度
        3. 推理质量
        
        Returns:
            0-1 的共识质量分数
        """
        if len(opinions) == 0:
            return 0.0
        
        # 1. 立场一致性（40%）
        stance_map = {
            "强烈买入": 2,
            "买入": 1,
            "观望": 0,
            "卖出": -1,
            "强烈卖出": -2
        }
        
        stance_values = [stance_map.get(op.get('stance', '观望'), 0) for op in opinions]
        avg_stance = sum(stance_values) / len(stance_values)
        variance = sum((v - avg_stance) ** 2 for v in stance_values) / len(stance_values)
        stance_score = max(0, 1 - variance / 4)  # 归一化
        
        # 2. 平均信心度（30%）
        confidences = [op.get('confidence', 0.5) for op in opinions]
        avg_confidence = sum(confidences) / len(confidences)
        
        # 3. 推理充分性（30%）
        # 简化版：检查是否有 key_factors
        reasoning_scores = [
            1.0 if len(op.get('key_factors', [])) >= 2 else 0.5
            for op in opinions
        ]
        avg_reasoning = sum(reasoning_scores) / len(reasoning_scores)
        
        # 加权平均
        consensus_quality = (
            stance_score * 0.4 +
            avg_confidence * 0.3 +
            avg_reasoning * 0.3
        )
        
        return consensus_quality
    
    def _check_second_order_changes(self, state: InvestmentState) -> List[str]:
        """
        检查二阶思维变化（思维的加速度）
        
        这是元认知的核心：不仅看观点变化，还要看变化的变化
        """
        alerts = []
        
        # 检查情绪加速度
        emotions = state.get('emotions', {})
        if hasattr(self, '_prev_emotions'):
            prev_fear = self._prev_emotions.get('market_fear_greed_index', 50)
            curr_fear = emotions.get('market_fear_greed_index', 50)
            
            if not hasattr(self, '_prev_prev_emotions'):
                self._prev_prev_emotions = self._prev_emotions
            
            prev_prev_fear = self._prev_prev_emotions.get('market_fear_greed_index', 50)
            
            # 计算加速度
            velocity_1 = curr_fear - prev_fear
            velocity_2 = prev_fear - prev_prev_fear
            acceleration = velocity_1 - velocity_2
            
            if abs(acceleration) > 10:
                alerts.append(f"情绪波动加速 (加速度: {acceleration:.1f})")
        
        self._prev_prev_emotions = getattr(self, '_prev_emotions', emotions)
        self._prev_emotions = emotions
        
        # 检查观点变化加速度
        opinions = state.get('master_opinions', [])
        historical_views = state.get('historical_views', [])
        
        if len(historical_views) >= 2:
            # 简化版：检查最近两次观点的变化幅度
            recent_change = self._calculate_opinion_change(
                historical_views[-1], opinions
            )
            prev_change = self._calculate_opinion_change(
                historical_views[-2], historical_views[-1]
            )
            
            if recent_change > prev_change * 2:
                alerts.append("观点转变速度加快")
        
        # 检查 lesson 应用效果的二阶变化
        lessons = state.get('lessons', [])
        if lessons:
            effectiveness_trend = self._analyze_lesson_effectiveness_trend(lessons)
            if effectiveness_trend < -0.2:
                alerts.append("历史教训的有效性在下降")
        
        return alerts
    
    def _calculate_opinion_change(self, old_opinions: List[Dict], new_opinions: List[Dict]) -> float:
        """计算观点变化幅度"""
        if not old_opinions or not new_opinions:
            return 0.0
        
        stance_map = {"强烈买入": 2, "买入": 1, "观望": 0, "卖出": -1, "强烈卖出": -2}
        
        old_avg = sum(stance_map.get(op.get('stance', '观望'), 0) for op in old_opinions) / len(old_opinions)
        new_avg = sum(stance_map.get(op.get('stance', '观望'), 0) for op in new_opinions) / len(new_opinions)
        
        return abs(new_avg - old_avg)
    
    def _analyze_lesson_effectiveness_trend(self, lessons: List[Dict]) -> float:
        """分析教训有效性趋势"""
        if len(lessons) < 2:
            return 0.0
        
        # 取最近的 lessons
        recent_lessons = lessons[-5:]
        
        success_rates = [l.get('success_rate', 0.5) for l in recent_lessons]
        
        if len(success_rates) < 2:
            return 0.0
        
        # 简单线性趋势
        trend = (success_rates[-1] - success_rates[0]) / len(success_rates)
        
        return trend
    
    def _generate_recommendation(
        self,
        consensus_quality: float,
        fallacies: List[str],
        biases: List[str],
        second_order_alerts: List[str]
    ) -> str:
        """生成元认知建议"""
        # 严重问题：升级
        if len(fallacies) > 2 or len(second_order_alerts) > 2:
            return "escalate"
        
        # 需要辩论
        if consensus_quality < self.consensus_threshold or len(fallacies) > 0:
            return "debate"
        
        # 需要重新思考
        if len(biases) > 1 or len(second_order_alerts) > 0:
            return "rethink"
        
        # 正常流程
        return "proceed"
    
    def _generate_meta_reasoning(
        self,
        opinions: List[Dict],
        consensus_quality: float,
        fallacies: List[str],
        biases: List[str],
        second_order_alerts: List[str]
    ) -> str:
        """生成元认知推理过程"""
        reasoning_parts = []
        
        reasoning_parts.append(f"分析了 {len(opinions)} 个 agent 的观点")
        reasoning_parts.append(f"共识质量为 {consensus_quality:.2%}")
        
        if fallacies:
            reasoning_parts.append(f"检测到 {len(fallacies)} 个逻辑谬误")
        
        if biases:
            reasoning_parts.append(f"发现 {len(biases)} 个认知偏见")
        
        if second_order_alerts:
            reasoning_parts.append(f"二阶思维发现 {len(second_order_alerts)} 个异常")
        
        return "；".join(reasoning_parts) + "。"
    
    def _check_extreme_divergence(self, opinions: List[Dict]) -> bool:
        """检查是否存在极端分化"""
        if len(opinions) < 2:
            return False
        
        stances = [op.get('stance', '观望') for op in opinions]
        
        # 同时存在"强烈买入"和"强烈卖出"
        if "强烈买入" in stances and "强烈卖出" in stances:
            return True
        
        # 同时存在"买入"和"卖出"且数量相当
        buy_count = sum(1 for s in stances if '买入' in s)
        sell_count = sum(1 for s in stances if '卖出' in s)
        
        if buy_count > 0 and sell_count > 0 and abs(buy_count - sell_count) <= 1:
            return True
        
        return False
    
    def _evaluate_thinking_dimension(self, state: InvestmentState) -> int:
        """
        评估当前思维维度
        
        1阶：只看数据本身
        2阶：看数据的变化（导数）
        3阶：看变化的变化（二阶导数）
        4阶：看变化趋势的稳定性
        5阶：看系统性模式
        """
        dimension = 1
        
        # 检查是否有历史比较（2阶）
        if state.get('historical_views') or state.get('historical_trades'):
            dimension = 2
        
        # 检查是否有加速度分析（3阶）
        if hasattr(self, '_prev_emotions') and hasattr(self, '_prev_prev_emotions'):
            dimension = 3
        
        # 检查是否有教训系统（4阶）
        if state.get('lessons'):
            dimension = 4
        
        # 检查是否有元认知反思（5阶）
        if state.get('meta_analysis'):
            dimension = 5
        
        return dimension


if __name__ == "__main__":
    # 测试元认知 Agent
    from meta_agent.core.state import create_initial_state
    
    agent = MetaCognitiveAgent()
    
    state = create_initial_state(
        symbol="AAPL",
        market_data={"price": 150.0},
        fundamental_data={"pe_ratio": 25.0}
    )
    
    # 添加一些测试观点
    state['master_opinions'] = [
        {
            "master_name": "巴菲特",
            "stance": "买入",
            "confidence": 0.8,
            "rationale": "高 ROE 且估值合理",
            "key_factors": ["ROE > 15%", "护城河"]
        },
        {
            "master_name": "林奇",
            "stance": "观望",
            "confidence": 0.6,
            "rationale": "PEG 略高",
            "key_factors": ["PEG > 1.5"]
        }
    ]
    
    print("✓ MetaCognitiveAgent 创建成功")
    
    should_debate, reason = agent.should_initiate_debate(state)
    print(f"是否需要辩论: {should_debate}")
    print(f"原因: {reason}")
