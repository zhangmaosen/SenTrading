"""
Meta-Cognitive Investment Agent
元认知投资决策系统

基于 LangGraph 的多 agent 元认知投资决策系统
"""

__version__ = "0.1.0"
__author__ = "SenTrading Team"

from meta_agent.core.state import (
    InvestmentState,
    BeliefState,
    EmotionState,
    MasterOpinion,
    MetaAnalysis,
    Lesson,
    create_initial_state
)

from meta_agent.agents.base_agent import BaseAgent, MasterAgent
from meta_agent.agents.belief_agent import BeliefAgent
from meta_agent.agents.master_agents import BuffettAgent, LynchAgent, SorosAgent
from meta_agent.agents.emotion_agent import EmotionAgent
from meta_agent.agents.meta_agent import MetaCognitiveAgent

from meta_agent.core.debate import DebateEngine

__all__ = [
    # State
    'InvestmentState',
    'BeliefState',
    'EmotionState',
    'MasterOpinion',
    'MetaAnalysis',
    'Lesson',
    'create_initial_state',
    
    # Base
    'BaseAgent',
    'MasterAgent',
    
    # Agents
    'BeliefAgent',
    'BuffettAgent',
    'LynchAgent',
    'SorosAgent',
    'EmotionAgent',
    'MetaCognitiveAgent',
    
    # Engine
    'DebateEngine'
]
