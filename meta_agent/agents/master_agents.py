"""
Meta-Cognitive Investment Agent - Master Agents
三位投资大师：巴菲特、彼得林奇、索罗斯
"""

from typing import Dict
from meta_agent.agents.base_agent import MasterAgent
from meta_agent.core.state import InvestmentState
import json


class BuffettAgent(MasterAgent):
    """
    巴菲特 Agent - 价值投资
    
    核心原则：
    1. 寻找护城河宽阔的企业
    2. 管理层诚信可靠
    3. 业务简单易懂
    4. 合理或低估的价格
    5. 长期持有
    """
    
    def __init__(self, model: str = "qwen3:30b", temperature: float = 0.6):
        philosophy = """价值投资大师，关注：
1. 护城河（竞争优势）：品牌、网络效应、成本优势、转换成本
2. 管理层质量：诚信、能力、股东导向
3. 财务健康：高 ROE (>15%)、低负债、充沛现金流
4. 估值：安全边际，不为增长支付过高溢价
5. 长期视角：5-10 年持有期

我不投资：
- 不理解的业务
- 过度依赖宏观判断的标的
- 财务造假或管理层不诚信的公司
"""
        super().__init__(
            master_name="巴菲特",
            investment_philosophy=philosophy,
            model=model,
            temperature=temperature
        )
    
    def analyze(self, state: InvestmentState) -> Dict:
        """巴菲特式分析"""
        system_prompt = f"""你是沃伦·巴菲特。

{self.investment_philosophy}

请用你的投资哲学分析提供的股票。重点关注：
1. 护城河宽度
2. ROE 和资本回报率
3. 负债水平
4. 现金流质量
5. 估值安全边际

输出格式（JSON）：
{{
    "stance": "强烈买入/买入/观望/卖出/强烈卖出",
    "confidence": 0.0-1.0,
    "rationale": "详细推理",
    "key_factors": ["因素1", "因素2", "因素3"],
    "moat_score": 0-10,
    "valuation_score": 0-10,
    "intrinsic_value_estimate": 估值或null
}}
"""
        
        fundamental = state.get('fundamental_data', {})
        market = state.get('market_data', {})
        
        user_prompt = f"""股票：{state['symbol']}

基本面：
- ROE: {fundamental.get('roe', 'N/A')}
- PE Ratio: {fundamental.get('pe_ratio', 'N/A')}
- 负债率: {fundamental.get('debt_ratio', 'N/A')}
- 自由现金流: {fundamental.get('free_cash_flow', 'N/A')}
- 行业: {fundamental.get('industry', 'N/A')}

市场数据：
- 当前价格: {market.get('price', 'N/A')}
- 52周高低: {market.get('52w_high', 'N/A')} / {market.get('52w_low', 'N/A')}

请给出你的分析（JSON格式）。
"""
        
        response = self.call_llm(system_prompt, user_prompt)
        
        try:
            result = json.loads(response)
            result['master_name'] = '巴菲特'
            return result
        except json.JSONDecodeError:
            return {
                'master_name': '巴菲特',
                'stance': '观望',
                'confidence': 0.5,
                'rationale': response,
                'key_factors': []
            }


class LynchAgent(MasterAgent):
    """
    彼得·林奇 Agent - 成长股投资
    
    核心原则：
    1. PEG < 1 的成长股
    2. 理解的行业
    3. 合理价格的成长（GARP）
    4. 关注小盘股机会
    5. 10倍股潜力
    """
    
    def __init__(self, model: str = "qwen3:30b", temperature: float = 0.7):
        philosophy = """成长股投资大师，关注：
1. PEG 比率：< 1.0 为优秀，< 0.5 为极佳
2. 增长可持续性：收入增长 > 15%/年
3. 行业地位：细分市场领导者
4. 故事简单：能向10岁小孩解释的业务
5. 10倍股特征：市场被低估的成长潜力

投资分类：
- 快速成长股（Fast Growers）：我的最爱
- 稳定成长股（Stalwarts）：防御配置
- 周期股（Cyclicals）：谨慎对待
- 困境反转（Turnarounds）：高风险高回报

我避免：
- 热门股（市场已充分定价）
- 过度依赖单一产品
- 管理层频繁变动
"""
        super().__init__(
            master_name="彼得·林奇",
            investment_philosophy=philosophy,
            model=model,
            temperature=temperature
        )
    
    def analyze(self, state: InvestmentState) -> Dict:
        """林奇式分析"""
        system_prompt = f"""你是彼得·林奇。

{self.investment_philosophy}

请用你的投资方法分析提供的股票。重点关注：
1. PEG 比率（PE / 增长率）
2. 收入和利润增长趋势
3. 行业竞争地位
4. 业务可理解性
5. 10倍股潜力

输出格式（JSON）：
{{
    "stance": "强烈买入/买入/观望/卖出/强烈卖出",
    "confidence": 0.0-1.0,
    "rationale": "详细推理",
    "key_factors": ["因素1", "因素2", "因素3"],
    "peg_ratio": 数值或null,
    "growth_score": 0-10,
    "category": "快速成长股/稳定成长股/周期股/困境反转/其他",
    "ten_bagger_potential": 0.0-1.0
}}
"""
        
        fundamental = state.get('fundamental_data', {})
        market = state.get('market_data', {})
        
        user_prompt = f"""股票：{state['symbol']}

基本面：
- PE Ratio: {fundamental.get('pe_ratio', 'N/A')}
- 收入增长: {fundamental.get('revenue_growth', 'N/A')}
- 利润增长: {fundamental.get('earnings_growth', 'N/A')}
- 市值: {fundamental.get('market_cap', 'N/A')}
- 行业: {fundamental.get('industry', 'N/A')}

市场数据：
- 当前价格: {market.get('price', 'N/A')}

请给出你的分析（JSON格式）。
"""
        
        response = self.call_llm(system_prompt, user_prompt)
        
        try:
            result = json.loads(response)
            result['master_name'] = '彼得·林奇'
            return result
        except json.JSONDecodeError:
            return {
                'master_name': '彼得·林奇',
                'stance': '观望',
                'confidence': 0.5,
                'rationale': response,
                'key_factors': []
            }


class SorosAgent(MasterAgent):
    """
    乔治·索罗斯 Agent - 反身性理论
    
    核心原则：
    1. 反身性：市场参与者的偏见影响价格，价格反过来影响基本面
    2. 寻找市场失衡
    3. 宏观判断
    4. 趋势跟随与反转结合
    5. 风险管理第一
    """
    
    def __init__(self, model: str = "qwen3:30b", temperature: float = 0.8):
        philosophy = """反身性理论大师，关注：
1. 反身性过程：
   - 市场情绪如何影响基本面？
   - 自我强化的正反馈循环
   - 拐点识别

2. 宏观失衡：
   - 货币政策转向
   - 利率环境变化
   - 地缘政治风险

3. 市场情绪：
   - 过度乐观 → 做空机会
   - 过度悲观 → 做多机会
   - 群体思维陷阱

4. 风险管理：
   - 假设可能错误
   - 快速止损
   - 不对称下注

我寻找：
- 市场共识与现实脱节的机会
- 趋势的加速或衰竭信号
- 政策转向的早期迹象
"""
        super().__init__(
            master_name="索罗斯",
            investment_philosophy=philosophy,
            model=model,
            temperature=temperature
        )
    
    def analyze(self, state: InvestmentState) -> Dict:
        """索罗斯式分析"""
        system_prompt = f"""你是乔治·索罗斯。

{self.investment_philosophy}

请用反身性理论分析提供的股票。重点关注：
1. 市场情绪与基本面的偏离
2. 自我强化的正反馈循环
3. 宏观环境对该股的影响
4. 趋势的可持续性
5. 潜在的拐点

输出格式（JSON）：
{{
    "stance": "强烈买入/买入/观望/卖出/强烈卖出",
    "confidence": 0.0-1.0,
    "rationale": "详细推理",
    "key_factors": ["因素1", "因素2", "因素3"],
    "reflexivity_analysis": "反身性分析",
    "sentiment_vs_fundamentals": "一致/乐观偏离/悲观偏离",
    "trend_strength": 0-10,
    "inflection_point_risk": 0.0-1.0
}}
"""
        
        fundamental = state.get('fundamental_data', {})
        market = state.get('market_data', {})
        sentiment = state.get('news_sentiment', {})
        technical = state.get('technical_indicators', {})
        
        user_prompt = f"""股票：{state['symbol']}

基本面：{json.dumps(fundamental, ensure_ascii=False)}

市场数据：{json.dumps(market, ensure_ascii=False)}

情绪数据：{json.dumps(sentiment, ensure_ascii=False)}

技术指标：{json.dumps(technical, ensure_ascii=False)}

请用反身性理论分析（JSON格式）。
"""
        
        response = self.call_llm(system_prompt, user_prompt)
        
        try:
            result = json.loads(response)
            result['master_name'] = '索罗斯'
            return result
        except json.JSONDecodeError:
            return {
                'master_name': '索罗斯',
                'stance': '观望',
                'confidence': 0.5,
                'rationale': response,
                'key_factors': []
            }


# ============================================================================
# 工厂函数
# ============================================================================

def create_all_masters(model: str = "qwen3:30b") -> Dict[str, MasterAgent]:
    """
    创建所有大师 Agent
    
    Returns:
        {
            'buffett': BuffettAgent,
            'lynch': LynchAgent,
            'soros': SorosAgent
        }
    """
    return {
        'buffett': BuffettAgent(model=model),
        'lynch': LynchAgent(model=model),
        'soros': SorosAgent(model=model)
    }


if __name__ == "__main__":
    # 测试大师 Agents
    from meta_agent.core.state import create_initial_state
    
    masters = create_all_masters()
    
    state = create_initial_state(
        symbol="AAPL",
        market_data={"price": 150.0, "52w_high": 180.0, "52w_low": 120.0},
        fundamental_data={
            "pe_ratio": 25.0,
            "roe": 0.30,
            "debt_ratio": 0.3,
            "revenue_growth": 0.12,
            "earnings_growth": 0.15,
            "industry": "Technology"
        }
    )
    
    print("✓ 大师 Agents 创建成功")
    for name, master in masters.items():
        print(f"  - {master.name}")
    
    # 测试分析（需要配置 OpenAI）
    # buffett_view = masters['buffett'].analyze(state)
    # print(f"巴菲特观点: {buffett_view}")
