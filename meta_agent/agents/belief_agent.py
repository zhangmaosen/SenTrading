"""
Meta-Cognitive Investment Agent - Belief System Agent
三观系统 Agent：价值观、风险观、时间观
"""

from typing import Dict, List
from meta_agent.agents.base_agent import BaseAgent
from meta_agent.core.state import InvestmentState, BeliefState
import json


class BeliefAgent(BaseAgent):
    """
    三观系统 Agent
    
    职责：
    1. 根据配置的投资哲学过滤标的
    2. 应用道德过滤器
    3. 评估风险容忍度匹配
    4. 检查时间周期匹配
    """
    
    def __init__(
        self,
        beliefs_config: Dict = None,
        model: str = "qwen3:30b",
        temperature: float = 0.5  # 三观系统需要更稳定，温度较低
    ):
        super().__init__(name="三观系统", model=model, temperature=temperature)
        
        # 加载三观配置
        self.beliefs = BeliefState(**(beliefs_config or {}))
    
    def analyze(self, state: InvestmentState) -> Dict:
        """
        分析标的是否符合三观
        
        Returns:
            {
                "pass_filter": bool,
                "alignment_score": float,
                "violations": List[str],
                "recommendations": List[str]
            }
        """
        symbol = state['symbol']
        fundamental = state['fundamental_data']
        
        # 构建分析提示
        system_prompt = self._get_belief_system_prompt()
        user_prompt = self._build_analysis_prompt(symbol, fundamental, state)
        
        response = self.call_llm(system_prompt, user_prompt, temperature=0.3)
        
        # 解析响应
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            # 如果解析失败，使用默认值
            result = {
                "pass_filter": True,
                "alignment_score": 0.5,
                "violations": [],
                "recommendations": ["请人工审核"],
                "reasoning": response
            }
        
        return result
    
    def express_view(self, state: InvestmentState) -> str:
        """
        表达三观系统的观点
        """
        analysis = self.analyze(state)
        
        if not analysis['pass_filter']:
            return f"""【三观系统】不推荐 {state['symbol']}

违规项：{', '.join(analysis['violations'])}

匹配度：{analysis['alignment_score']:.2f}

建议：{'; '.join(analysis['recommendations'])}
"""
        
        return f"""【三观系统】{state['symbol']} 通过筛选

匹配度：{analysis['alignment_score']:.2f}

符合投资哲学：{self.beliefs.investment_philosophy}
风险容忍度：{self.beliefs.risk_tolerance:.2f}
时间周期：{self.beliefs.time_horizon}

建议：{'; '.join(analysis['recommendations'])}
"""
    
    def argue(self, conflict: Dict, state: InvestmentState) -> str:
        """
        三观系统在辩论中的论证
        """
        system_prompt = f"""你是投资决策系统中的三观系统。

你的投资原则：
- 价值取向：{self.beliefs.value_orientation}
- 风险承受度：{self.beliefs.risk_tolerance}
- 时间周期：{self.beliefs.time_horizon}
- 道德过滤：{', '.join(self.beliefs.ethical_filters) if self.beliefs.ethical_filters else '无'}

投资哲学：{self.beliefs.investment_philosophy}

现在出现了以下冲突：
{conflict.get('description', '')}

请从三观系统的角度阐述你的立场。坚守投资原则，但也要理性看待其他观点。
"""
        
        user_prompt = f"""冲突详情：
{json.dumps(conflict, ensure_ascii=False, indent=2)}

股票：{state['symbol']}

请阐述你的论据（200字以内）。
"""
        
        return self.call_llm(system_prompt, user_prompt)
    
    def update_stance(self, meta_analysis: Dict, state: InvestmentState) -> Dict:
        """
        根据元认知调整立场
        
        注意：三观系统通常不会轻易改变，除非发现新的重大信息
        """
        system_prompt = f"""你是三观系统。

元认知 agent 提供了以下分析：
{json.dumps(meta_analysis, ensure_ascii=False, indent=2)}

你的投资原则（通常不轻易改变）：
- 价值取向：{self.beliefs.value_orientation}
- 风险承受度：{self.beliefs.risk_tolerance}
- 时间周期：{self.beliefs.time_horizon}

请考虑是否需要调整立场。三观系统应该稳定，只在发现重大原则性问题时调整。

输出格式（JSON）：
{{
    "adjusted": true/false,
    "new_alignment_score": 0.0-1.0,
    "reasoning": "调整理由或坚持理由"
}}
"""
        
        user_prompt = f"针对 {state['symbol']}，请给出你的调整结果。"
        
        response = self.call_llm(system_prompt, user_prompt, temperature=0.2)
        
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            result = {
                "adjusted": False,
                "new_alignment_score": 0.5,
                "reasoning": response
            }
        
        # 记录观点历史
        self.record_view({
            "timestamp": state.get("timestamp", ""),
            "stance": "通过" if result.get("new_alignment_score", 0) > 0.6 else "不通过",
            "confidence": result.get("new_alignment_score", 0.5)
        })
        
        return result
    
    # ========================================================================
    # 内部辅助方法
    # ========================================================================
    
    def _get_belief_system_prompt(self) -> str:
        """获取三观系统的系统提示"""
        return f"""你是投资决策系统中的三观系统（Belief System）。

你的角色是根据预设的投资原则对标的进行初步筛选。

投资原则：
1. 价值取向：{self.beliefs.value_orientation}
2. 风险承受度：{self.beliefs.risk_tolerance} (0=极低风险，1=高风险)
3. 投资周期：{self.beliefs.time_horizon}
4. 道德过滤器：{', '.join(self.beliefs.ethical_filters) if self.beliefs.ethical_filters else '无特殊限制'}

投资哲学：
{self.beliefs.investment_philosophy if self.beliefs.investment_philosophy else '未设定明确哲学'}

你的任务：
- 检查标的是否违反道德过滤器
- 评估标的与投资哲学的匹配度
- 检查风险水平是否在容忍范围内
- 检查投资周期是否匹配

输出格式（严格 JSON）：
{{
    "pass_filter": true/false,
    "alignment_score": 0.0-1.0,
    "violations": ["违规项1", "违规项2"],
    "recommendations": ["建议1", "建议2"],
    "reasoning": "详细推理过程"
}}
"""
    
    def _build_analysis_prompt(
        self,
        symbol: str,
        fundamental: Dict,
        state: InvestmentState
    ) -> str:
        """构建分析提示"""
        return f"""请分析以下标的：

股票代码：{symbol}

基本面数据：
{json.dumps(fundamental, ensure_ascii=False, indent=2)}

市场数据：
{json.dumps(state.get('market_data', {}), ensure_ascii=False, indent=2)}

技术指标：
{json.dumps(state.get('technical_indicators', {}), ensure_ascii=False, indent=2)}

请根据三观系统的投资原则进行筛选，输出 JSON 格式的分析结果。
"""
    
    def apply_ethical_filters(self, company_info: Dict) -> List[str]:
        """
        应用道德过滤器
        
        Args:
            company_info: 公司信息字典
        
        Returns:
            违规项列表
        """
        violations = []
        
        if not self.beliefs.ethical_filters:
            return violations
        
        # 简化版：实际应该调用 LLM 或使用行业数据库
        company_name = company_info.get('name', '').lower()
        industry = company_info.get('industry', '').lower()
        
        for filter_rule in self.beliefs.ethical_filters:
            rule_lower = filter_rule.lower()
            
            if '烟草' in rule_lower and ('tobacco' in industry or '烟' in company_name):
                violations.append(f"违反道德过滤器：{filter_rule}")
            
            if '军工' in rule_lower and ('defense' in industry or 'weapon' in industry):
                violations.append(f"违反道德过滤器：{filter_rule}")
            
            # 可以扩展更多规则...
        
        return violations
    
    def calculate_risk_match(self, volatility: float, beta: float) -> float:
        """
        计算风险匹配度
        
        Args:
            volatility: 波动率
            beta: 贝塔值
        
        Returns:
            匹配度 0-1
        """
        # 简化版风险匹配逻辑
        risk_score = (volatility + abs(beta)) / 2
        
        # 风险容忍度越高，对高风险标的的匹配度越高
        if self.beliefs.risk_tolerance > 0.7:  # 高风险偏好
            return min(1.0, risk_score)
        elif self.beliefs.risk_tolerance > 0.4:  # 中等风险
            return 1.0 - abs(risk_score - 0.5)
        else:  # 低风险偏好
            return 1.0 - risk_score
    
    def check_time_horizon_match(self, growth_type: str) -> bool:
        """
        检查时间周期匹配
        
        Args:
            growth_type: 成长类型（快速成长/稳定成长/价值型）
        
        Returns:
            是否匹配
        """
        if self.beliefs.time_horizon == "长线":
            return growth_type in ["稳定成长", "价值型"]
        elif self.beliefs.time_horizon == "中线":
            return growth_type in ["稳定成长", "快速成长"]
        else:  # 短线
            return growth_type in ["快速成长", "波动型"]


if __name__ == "__main__":
    # 测试三观系统
    from meta_agent.core.state import create_initial_state
    
    # 创建配置
    beliefs_config = {
        "value_orientation": "价值投资",
        "risk_tolerance": 0.3,
        "time_horizon": "长线",
        "ethical_filters": ["不投烟草", "不投军工"],
        "investment_philosophy": "寻找被低估的优质企业，长期持有"
    }
    
    agent = BeliefAgent(beliefs_config=beliefs_config)
    
    state = create_initial_state(
        symbol="AAPL",
        market_data={"price": 150.0, "volume": 1000000},
        fundamental_data={
            "pe_ratio": 25.0,
            "roe": 0.30,
            "industry": "Technology",
            "name": "Apple Inc."
        }
    )
    
    print("✓ BeliefAgent 创建成功")
    print(f"投资哲学: {agent.beliefs.investment_philosophy}")
    print(f"风险容忍度: {agent.beliefs.risk_tolerance}")
    
    # 测试分析（需要配置 OpenAI）
    # analysis = agent.analyze(state)
    # print(f"分析结果: {analysis}")
