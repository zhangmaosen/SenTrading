"""
Meta-Cognitive Investment Agent - State Definitions
定义 LangGraph 使用的全局状态结构
"""

from typing import TypedDict, List, Dict, Annotated, Literal, Optional
import operator
from datetime import datetime
from pydantic import BaseModel, Field


# ============================================================================
# 子状态定义
# ============================================================================

class BeliefState(BaseModel):
    """三观系统状态"""
    value_orientation: Literal["价值投资", "成长投资", "混合", "量化"] = "价值投资"
    risk_tolerance: float = Field(default=0.5, ge=0.0, le=1.0, description="风险承受度 0-1")
    time_horizon: Literal["短线", "中线", "长线"] = "长线"
    ethical_filters: List[str] = Field(default_factory=list, description="道德过滤器")
    investment_philosophy: str = Field(default="", description="投资哲学描述")
    
    class Config:
        json_schema_extra = {
            "example": {
                "value_orientation": "价值投资",
                "risk_tolerance": 0.3,
                "time_horizon": "长线",
                "ethical_filters": ["不投烟草", "不投军工"],
                "investment_philosophy": "寻找被低估的优质企业，长期持有"
            }
        }


class EmotionState(BaseModel):
    """情绪与偏见状态"""
    market_fear_greed_index: float = Field(default=50.0, ge=0.0, le=100.0)
    overconfidence_level: float = Field(default=0.5, ge=0.0, le=1.0)
    loss_aversion_bias: float = Field(default=2.0, ge=1.0, le=3.0, description="损失厌恶系数")
    recency_bias: float = Field(default=0.5, ge=0.0, le=1.0)
    active_biases: List[str] = Field(default_factory=list)
    current_mood: Literal["恐慌", "谨慎", "中性", "乐观", "贪婪"] = "中性"
    
    class Config:
        json_schema_extra = {
            "example": {
                "market_fear_greed_index": 25.0,
                "overconfidence_level": 0.3,
                "loss_aversion_bias": 2.5,
                "recency_bias": 0.7,
                "active_biases": ["确认偏差", "锚定效应"],
                "current_mood": "谨慎"
            }
        }


class MasterOpinion(BaseModel):
    """大师意见"""
    master_name: str
    stance: Literal["强烈买入", "买入", "观望", "卖出", "强烈卖出"]
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str
    key_factors: List[str]
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    class Config:
        json_schema_extra = {
            "example": {
                "master_name": "巴菲特",
                "stance": "买入",
                "confidence": 0.75,
                "rationale": "公司具有宽阔的护城河，管理层诚信，估值合理",
                "key_factors": ["ROE > 15%", "负债率低", "现金流充沛"],
                "timestamp": "2025-11-02T10:30:00"
            }
        }


class MetaAnalysis(BaseModel):
    """元认知分析结果"""
    thinking_mode_dimension: int = Field(default=1, ge=1, le=5, description="当前思维维度")
    detected_fallacies: List[str] = Field(default_factory=list)
    detected_biases: List[str] = Field(default_factory=list)
    consensus_quality: float = Field(default=0.0, ge=0.0, le=1.0)
    recommendation: Literal["proceed", "rethink", "escalate", "debate"] = "proceed"
    second_order_alerts: List[str] = Field(default_factory=list, description="二阶思维警告")
    reasoning: str = Field(default="", description="元认知推理过程")
    
    class Config:
        json_schema_extra = {
            "example": {
                "thinking_mode_dimension": 3,
                "detected_fallacies": ["确认偏差", "过度自信"],
                "detected_biases": [],
                "consensus_quality": 0.65,
                "recommendation": "debate",
                "second_order_alerts": ["观点转变速度过快"],
                "reasoning": "各 agent 间存在显著分歧，需要辩论"
            }
        }


class Lesson(BaseModel):
    """历史教训"""
    content: str
    timeframe: Literal["day", "month", "year"]
    learned_date: str = Field(default_factory=lambda: datetime.now().isoformat())
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    application_count: int = Field(default=0, ge=0)
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    performance_improvement: Dict[str, float] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "不要在市场恐慌时追加杠杆",
                "timeframe": "month",
                "learned_date": "2025-10-15T14:20:00",
                "confidence": 0.85,
                "application_count": 12,
                "success_rate": 0.75,
                "performance_improvement": {"sharpe_ratio": 0.15, "max_drawdown": -0.05}
            }
        }


class DebateRound(BaseModel):
    """辩论轮次记录"""
    round_number: int
    topic: str
    pro_arguments: List[str]
    con_arguments: List[str]
    neutral_insights: List[str]
    resolution: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "round_number": 1,
                "topic": "是否应该在当前价格买入 AAPL",
                "pro_arguments": ["估值合理", "基本面强劲"],
                "con_arguments": ["宏观环境不利", "短期超买"],
                "neutral_insights": ["可以分批建仓"],
                "resolution": "达成共识：分批买入"
            }
        }


class WatchListItem(BaseModel):
    """观察清单项目"""
    symbol: str
    target_price: float
    current_price: float
    reason: str
    added_date: str = Field(default_factory=lambda: datetime.now().isoformat())
    patience_months: int = Field(default=24, description="愿意等待的月数")
    quality_score: float = Field(ge=0.0, le=100.0, description="标的质量评分")


# ============================================================================
# 主状态定义
# ============================================================================

class InvestmentState(TypedDict):
    """
    全局投资决策状态
    使用 TypedDict 以兼容 LangGraph 的类型检查
    """
    # ========================================================================
    # 输入数据
    # ========================================================================
    symbol: str
    market_data: Dict
    fundamental_data: Dict
    news_sentiment: Dict
    technical_indicators: Dict
    
    # ========================================================================
    # Agent 状态
    # ========================================================================
    beliefs: Dict  # BeliefState 的字典表示
    emotions: Dict  # EmotionState 的字典表示
    master_opinions: Annotated[List[Dict], operator.add]  # MasterOpinion 列表
    
    # ========================================================================
    # 元认知状态
    # ========================================================================
    meta_analysis: Dict  # MetaAnalysis 的字典表示
    thinking_history: Annotated[List[str], operator.add]  # 思维过程记录
    
    # ========================================================================
    # 历史与学习
    # ========================================================================
    lessons: Annotated[List[Dict], operator.add]  # Lesson 列表
    historical_trades: List[Dict]
    historical_views: List[Dict]  # 用于二阶思维计算
    
    # ========================================================================
    # 辩论过程
    # ========================================================================
    debate_rounds: Annotated[List[Dict], operator.add]  # DebateRound 列表
    consensus_attempts: int
    max_debate_rounds: int
    
    # ========================================================================
    # 决策输出
    # ========================================================================
    final_decision: Optional[Dict]
    decision_confidence: float
    action: Literal["buy", "sell", "hold", "watch"]
    watch_list_updates: Annotated[List[Dict], operator.add]  # WatchListItem 列表
    
    # ========================================================================
    # 回测相关
    # ========================================================================
    backtest_results: Dict
    optimization_config: Dict  # 多目标优化配置
    

# ============================================================================
# 辅助函数
# ============================================================================

def create_initial_state(
    symbol: str,
    market_data: Dict,
    fundamental_data: Dict,
    beliefs_config: Optional[Dict] = None,
    optimization_config: Optional[Dict] = None
) -> InvestmentState:
    """
    创建初始状态
    
    Args:
        symbol: 股票代码
        market_data: 市场数据
        fundamental_data: 基本面数据
        beliefs_config: 三观系统配置
        optimization_config: 优化目标配置
    
    Returns:
        初始化的 InvestmentState
    """
    default_beliefs = BeliefState(**(beliefs_config or {}))
    default_emotions = EmotionState()
    
    default_optimization = optimization_config or {
        'objectives': {
            'return': {'weight': 0.4, 'target': 'maximize'},
            'sharpe_ratio': {'weight': 0.3, 'target': 'maximize'},
            'max_drawdown': {'weight': 0.2, 'target': 'minimize'},
            'volatility': {'weight': 0.1, 'target': 'minimize'}
        },
        'constraints': {
            'min_return': 0.05,
            'max_drawdown': 0.20
        }
    }
    
    return InvestmentState(
        # 输入
        symbol=symbol,
        market_data=market_data,
        fundamental_data=fundamental_data,
        news_sentiment={},
        technical_indicators={},
        
        # Agent 状态
        beliefs=default_beliefs.model_dump(),
        emotions=default_emotions.model_dump(),
        master_opinions=[],
        
        # 元认知
        meta_analysis={},
        thinking_history=[],
        
        # 历史
        lessons=[],
        historical_trades=[],
        historical_views=[],
        
        # 辩论
        debate_rounds=[],
        consensus_attempts=0,
        max_debate_rounds=3,
        
        # 决策
        final_decision=None,
        decision_confidence=0.0,
        action="hold",
        watch_list_updates=[],
        
        # 回测
        backtest_results={},
        optimization_config=default_optimization
    )


if __name__ == "__main__":
    # 测试状态创建
    state = create_initial_state(
        symbol="AAPL",
        market_data={"price": 150.0, "volume": 1000000},
        fundamental_data={"pe_ratio": 25.0, "roe": 0.30}
    )
    
    print("✓ State 创建成功")
    print(f"Symbol: {state['symbol']}")
    print(f"Beliefs: {state['beliefs']}")
