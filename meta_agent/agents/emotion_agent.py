"""
Meta-Cognitive Investment Agent - Emotion & Bias Agent
情绪与偏见 Agent：模拟市场情绪和常见认知偏差
"""

from typing import Dict, List
from meta_agent.agents.base_agent import BaseAgent
from meta_agent.core.state import InvestmentState, EmotionState
import json
import math


class EmotionAgent(BaseAgent):
    """
    情绪与偏见 Agent
    
    职责：
    1. 评估当前市场情绪（恐慌 vs 贪婪）
    2. 检测可能的认知偏差
    3. 模拟情绪对决策的影响
    4. 提醒理性决策
    """
    
    COMMON_BIASES = [
        "确认偏差",  # Confirmation bias
        "锚定效应",  # Anchoring
        "损失厌恶",  # Loss aversion
        "羊群效应",  # Herding
        "过度自信",  # Overconfidence
        "近因偏差",  # Recency bias
        "沉没成本谬误",  # Sunk cost fallacy
        "可得性偏差"  # Availability heuristic
    ]
    
    def __init__(self, model: str = "qwen3:30b", temperature: float = 0.9):
        super().__init__(name="情绪与偏见系统", model=model, temperature=temperature)
        self.emotion_state = EmotionState()
    
    def analyze(self, state: InvestmentState) -> Dict:
        """
        分析情绪与偏见
        
        Returns:
            {
                "market_sentiment": "恐慌/谨慎/中性/乐观/贪婪",
                "active_biases": List[str],
                "bias_warnings": List[str],
                "emotional_recommendation": str
            }
        """
        # 更新市场情绪指数
        self._update_fear_greed_index(state)
        
        # 检测偏见
        detected_biases = self._detect_biases(state)
        
        # 生成警告
        warnings = self._generate_warnings(detected_biases, state)
        
        return {
            "market_sentiment": self.emotion_state.current_mood,
            "fear_greed_index": self.emotion_state.market_fear_greed_index,
            "active_biases": detected_biases,
            "bias_warnings": warnings,
            "emotional_recommendation": self._get_emotional_recommendation(),
            "overconfidence_level": self.emotion_state.overconfidence_level,
            "loss_aversion": self.emotion_state.loss_aversion_bias
        }
    
    def express_view(self, state: InvestmentState) -> str:
        """表达情绪系统的观点"""
        analysis = self.analyze(state)
        
        sentiment_emoji = {
            "恐慌": "😱",
            "谨慎": "😰",
            "中性": "😐",
            "乐观": "😊",
            "贪婪": "🤑"
        }
        
        emoji = sentiment_emoji.get(analysis['market_sentiment'], "")
        
        view = f"""【情绪与偏见系统】{emoji}

市场情绪：{analysis['market_sentiment']} (恐慌贪婪指数：{analysis['fear_greed_index']:.1f})

检测到的偏见：
{chr(10).join(f"  • {bias}" for bias in analysis['active_biases']) if analysis['active_biases'] else "  无明显偏见"}

警告：
{chr(10).join(f"  ⚠️ {warning}" for warning in analysis['bias_warnings'])}

情绪建议：{analysis['emotional_recommendation']}
"""
        return view
    
    def argue(self, conflict: Dict, state: InvestmentState) -> str:
        """情绪系统在辩论中的论证"""
        system_prompt = f"""你是情绪与偏见系统。

你的角色是提醒决策者注意可能的情绪干扰和认知偏差。

当前市场情绪：{self.emotion_state.current_mood}
恐慌贪婪指数：{self.emotion_state.market_fear_greed_index:.1f}

已检测到的偏见：{', '.join(self.emotion_state.active_biases)}

现在出现了冲突：
{conflict.get('description', '')}

请从情绪和偏见的角度分析这个冲突，指出可能存在的非理性因素。
"""
        
        user_prompt = f"""冲突：{json.dumps(conflict, ensure_ascii=False, indent=2)}

请阐述情绪可能如何影响了各方的观点（150字以内）。
"""
        
        return self.call_llm(system_prompt, user_prompt)
    
    def update_stance(self, meta_analysis: Dict, state: InvestmentState) -> Dict:
        """根据元认知调整情绪评估"""
        # 检查二阶情绪变化
        emotion_velocity = self._calculate_emotion_velocity()
        emotion_acceleration = self._calculate_emotion_acceleration()
        
        result = {
            "emotion_velocity": emotion_velocity,
            "emotion_acceleration": emotion_acceleration,
            "alert": None
        }
        
        # 如果情绪波动加速，发出警告
        if abs(emotion_acceleration) > 2.0:
            result["alert"] = "情绪波动剧烈加速，建议暂缓决策"
        
        return result
    
    # ========================================================================
    # 内部辅助方法
    # ========================================================================
    
    def _update_fear_greed_index(self, state: InvestmentState) -> None:
        """更新恐慌贪婪指数（0-100）"""
        # 简化版：基于市场数据和新闻情绪
        market = state.get('market_data', {})
        sentiment = state.get('news_sentiment', {})
        technical = state.get('technical_indicators', {})
        
        # 因素1：价格动量（30%）
        price_change = market.get('price_change_pct', 0)
        momentum_score = 50 + min(50, max(-50, price_change * 10))
        
        # 因素2：波动率（20%）
        volatility = technical.get('volatility', 0.2)
        volatility_score = 50 - min(50, volatility * 100)
        
        # 因素3：新闻情绪（30%）
        news_score = sentiment.get('sentiment_score', 50)
        
        # 因素4：市场宽度（20%）
        market_breadth = technical.get('advance_decline_ratio', 0.5)
        breadth_score = market_breadth * 100
        
        # 加权平均
        fear_greed = (
            momentum_score * 0.3 +
            volatility_score * 0.2 +
            news_score * 0.3 +
            breadth_score * 0.2
        )
        
        self.emotion_state.market_fear_greed_index = max(0, min(100, fear_greed))
        
        # 更新情绪分类
        if fear_greed < 20:
            self.emotion_state.current_mood = "恐慌"
        elif fear_greed < 40:
            self.emotion_state.current_mood = "谨慎"
        elif fear_greed < 60:
            self.emotion_state.current_mood = "中性"
        elif fear_greed < 80:
            self.emotion_state.current_mood = "乐观"
        else:
            self.emotion_state.current_mood = "贪婪"
    
    def _detect_biases(self, state: InvestmentState) -> List[str]:
        """检测可能的认知偏差"""
        detected = []
        
        market = state.get('market_data', {})
        historical = state.get('historical_trades', [])
        
        # 1. 确认偏差：只关注支持已有观点的信息
        if len(historical) > 0:
            recent_trades = historical[-5:]
            if all(t.get('result') == 'profit' for t in recent_trades):
                detected.append("确认偏差（连续盈利可能导致只看利好）")
                self.emotion_state.overconfidence_level = min(1.0, 0.7)
        
        # 2. 锚定效应：过度依赖初始价格
        entry_price = market.get('entry_price')
        current_price = market.get('price')
        if entry_price and current_price:
            if abs(current_price - entry_price) / entry_price > 0.2:
                detected.append("锚定效应（可能过度关注买入价格）")
        
        # 3. 损失厌恶
        if historical and any(t.get('result') == 'loss' for t in historical[-3:]):
            detected.append("损失厌恶（近期亏损可能影响风险判断）")
            self.emotion_state.loss_aversion_bias = 2.5
        
        # 4. 羊群效应
        if self.emotion_state.market_fear_greed_index > 80:
            detected.append("羊群效应（市场极度贪婪时警惕跟风）")
        elif self.emotion_state.market_fear_greed_index < 20:
            detected.append("羊群效应（市场极度恐慌时警惕跟风抛售）")
        
        # 5. 近因偏差
        recent_news = state.get('news_sentiment', {}).get('recent_headlines', [])
        if len(recent_news) > 3:
            detected.append("近因偏差（近期新闻可能过度影响判断）")
            self.emotion_state.recency_bias = 0.8
        
        self.emotion_state.active_biases = detected
        return detected
    
    def _generate_warnings(self, biases: List[str], state: InvestmentState) -> List[str]:
        """根据检测到的偏见生成警告"""
        warnings = []
        
        for bias in biases:
            if "确认偏差" in bias:
                warnings.append("主动寻找反面证据")
            elif "锚定效应" in bias:
                warnings.append("忽略买入价格，基于当前价值判断")
            elif "损失厌恶" in bias:
                warnings.append("理性评估风险，避免因亏损而恐慌")
            elif "羊群效应" in bias:
                warnings.append("独立思考，不盲目跟随市场情绪")
            elif "近因偏差" in bias:
                warnings.append("考虑长期趋势，不被短期新闻左右")
        
        # 极端情绪警告
        if self.emotion_state.market_fear_greed_index > 85:
            warnings.append("⚠️ 市场极度贪婪，保持冷静")
        elif self.emotion_state.market_fear_greed_index < 15:
            warnings.append("⚠️ 市场极度恐慌，可能是机会")
        
        return warnings
    
    def _get_emotional_recommendation(self) -> str:
        """获取情绪建议"""
        mood = self.emotion_state.current_mood
        
        recommendations = {
            "恐慌": "市场恐慌时往往是好的买入机会，但需确认基本面",
            "谨慎": "适度谨慎是健康的，继续保持理性分析",
            "中性": "市场情绪中性，可以按正常流程决策",
            "乐观": "适度乐观，但警惕过度自信",
            "贪婪": "市场贪婪时应更加谨慎，警惕高估风险"
        }
        
        return recommendations.get(mood, "保持理性，基于数据决策")
    
    def _calculate_emotion_velocity(self) -> float:
        """计算情绪变化速度"""
        if not hasattr(self, '_emotion_history'):
            self._emotion_history = []
        
        self._emotion_history.append(self.emotion_state.market_fear_greed_index)
        
        if len(self._emotion_history) < 2:
            return 0.0
        
        return self._emotion_history[-1] - self._emotion_history[-2]
    
    def _calculate_emotion_acceleration(self) -> float:
        """计算情绪变化加速度（二阶导数）"""
        if not hasattr(self, '_emotion_history') or len(self._emotion_history) < 3:
            return 0.0
        
        velocities = [
            self._emotion_history[i] - self._emotion_history[i-1]
            for i in range(1, len(self._emotion_history))
        ]
        
        if len(velocities) < 2:
            return 0.0
        
        return velocities[-1] - velocities[-2]


if __name__ == "__main__":
    # 测试情绪 Agent
    from meta_agent.core.state import create_initial_state
    
    agent = EmotionAgent()
    
    state = create_initial_state(
        symbol="AAPL",
        market_data={
            "price": 150.0,
            "price_change_pct": 0.05,
            "entry_price": 120.0
        },
        fundamental_data={"pe_ratio": 25.0}
    )
    
    # 添加历史交易
    state['historical_trades'] = [
        {"symbol": "AAPL", "result": "profit"},
        {"symbol": "MSFT", "result": "profit"},
        {"symbol": "GOOGL", "result": "loss"}
    ]
    
    print("✓ EmotionAgent 创建成功")
    analysis = agent.analyze(state)
    print(f"市场情绪: {analysis['market_sentiment']}")
    print(f"检测到的偏见: {analysis['active_biases']}")
