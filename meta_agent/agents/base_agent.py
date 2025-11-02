"""
Meta-Cognitive Investment Agent - Base Agent Interface
所有 agent 的抽象基类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from meta_agent.utils.llm_provider import get_llm_provider
from meta_agent.core.state import InvestmentState, MasterOpinion


class BaseAgent(ABC):
    """
    Agent 基类
    
    所有 micro-agent 必须实现此接口
    """
    
    def __init__(
        self,
        name: str,
        model: str = "qwen3:30b",
        temperature: float = 0.7
    ):
        """
        初始化 Agent
        
        Args:
            name: Agent 名称
            model: LLM 模型名称 (默认 "qwen3:30b" for Ollama)
            temperature: 生成温度
        """
        self.name = name
        self.model = model
        self.temperature = temperature
        self.llm = get_llm_provider()
        self.view_history: List[Dict] = []  # 用于二阶思维计算
    
    @abstractmethod
    def analyze(self, state: InvestmentState) -> Dict:
        """
        分析当前状态，生成观点
        
        Args:
            state: 全局投资状态
        
        Returns:
            分析结果字典，包含观点、推理过程等
        """
        pass
    
    @abstractmethod
    def express_view(self, state: InvestmentState) -> str:
        """
        表达观点（用于辩论第一轮）
        
        Args:
            state: 全局投资状态
        
        Returns:
            观点陈述字符串
        """
        pass
    
    @abstractmethod
    def argue(self, conflict: Dict, state: InvestmentState) -> str:
        """
        参与辩论（针对冲突进行论证）
        
        Args:
            conflict: 检测到的冲突信息
            state: 全局投资状态
        
        Returns:
            辩论论述字符串
        """
        pass
    
    @abstractmethod
    def update_stance(self, meta_analysis: Dict, state: InvestmentState) -> Dict:
        """
        根据元认知分析调整立场（辩论第三轮）
        
        Args:
            meta_analysis: 元认知 agent 的分析结果
            state: 全局投资状态
        
        Returns:
            调整后的立场字典
        """
        pass
    
    # ========================================================================
    # 工具方法
    # ========================================================================
    
    def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: int = 12800
    ) -> str:
        """
        调用 LLM 生成响应
        
        Args:
            system_prompt: 系统提示
            user_prompt: 用户提示
            temperature: 生成温度（None 则使用默认值）
            max_tokens: 最大 token 数
        
        Returns:
            LLM 响应文本
        """
        temp = temperature if temperature is not None else self.temperature
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = self.llm.chat_completion(
            messages=messages,
            model=self.model,
            temperature=temp,
            max_tokens=max_tokens
        )
        
        return response.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    def record_view(self, view: Dict) -> None:
        """
        记录观点历史（用于计算二阶导数）
        
        Args:
            view: 观点字典，需包含 timestamp, stance, confidence 等
        """
        self.view_history.append(view)
        
        # 保留最近 100 条记录
        if len(self.view_history) > 100:
            self.view_history = self.view_history[-100:]
    
    def calculate_view_velocity(self) -> float:
        """
        计算观点变化速度（一阶导数）
        
        Returns:
            变化速度（单位：stance 变化 / 时间）
        """
        if len(self.view_history) < 2:
            return 0.0
        
        stance_map = {
            "强烈买入": 2,
            "买入": 1,
            "观望": 0,
            "卖出": -1,
            "强烈卖出": -2
        }
        
        last_view = self.view_history[-1]
        prev_view = self.view_history[-2]
        
        last_stance = stance_map.get(last_view.get("stance", "观望"), 0)
        prev_stance = stance_map.get(prev_view.get("stance", "观望"), 0)
        
        return last_stance - prev_stance
    
    def calculate_view_acceleration(self) -> float:
        """
        计算观点变化加速度（二阶导数）
        
        这是二阶思维的核心：不仅看变化，还要看变化的变化
        
        Returns:
            变化加速度
        """
        if len(self.view_history) < 3:
            return 0.0
        
        stance_map = {
            "强烈买入": 2,
            "买入": 1,
            "观望": 0,
            "卖出": -1,
            "强烈卖出": -2
        }
        
        # 取最近三个观点
        views = self.view_history[-3:]
        stances = [stance_map.get(v.get("stance", "观望"), 0) for v in views]
        
        # 计算速度
        velocity_1 = stances[1] - stances[0]  # t1-t0
        velocity_2 = stances[2] - stances[1]  # t2-t1
        
        # 加速度 = 速度变化
        acceleration = velocity_2 - velocity_1
        
        return acceleration
    
    def get_system_prompt_template(self) -> str:
        """
        获取 Agent 的系统提示模板
        
        子类可以覆盖此方法提供自定义模板
        
        Returns:
            系统提示字符串
        """
        return f"""你是投资决策系统中的 {self.name} agent。

你的任务是基于提供的信息进行分析，并生成你的观点。

重要原则：
1. 保持客观和理性
2. 基于数据和事实
3. 明确表达你的推理过程
4. 承认不确定性
5. 避免常见的认知偏见
"""


class MasterAgent(BaseAgent):
    """
    大师 Agent 基类
    
    巴菲特、彼得林奇、索罗斯等继承此类
    """
    
    def __init__(
        self,
        master_name: str,
        investment_philosophy: str,
        model: str = "qwen3:30b",
        temperature: float = 0.7
    ):
        super().__init__(name=master_name, model=model, temperature=temperature)
        self.investment_philosophy = investment_philosophy
    
    def analyze(self, state: InvestmentState) -> Dict:
        """默认实现：调用 LLM 生成大师观点"""
        system_prompt = f"""你是 {self.name}。

投资哲学：{self.investment_philosophy}

请根据你的投资哲学分析提供的股票信息，并给出你的观点。

输出格式（JSON）：
{{
    "stance": "买入/观望/卖出",
    "confidence": 0.0-1.0,
    "rationale": "详细推理",
    "key_factors": ["关键因素1", "关键因素2"]
}}
"""
        
        user_prompt = f"""股票代码：{state['symbol']}

市场数据：{state['market_data']}

基本面数据：{state['fundamental_data']}

请给出你的分析。
"""
        
        response = self.call_llm(system_prompt, user_prompt)
        
        # 简化版：实际应解析 JSON
        return {
            "master_name": self.name,
            "raw_response": response
        }
    
    def express_view(self, state: InvestmentState) -> str:
        """表达大师观点"""
        analysis = self.analyze(state)
        return analysis.get("raw_response", "")
    
    def argue(self, conflict: Dict, state: InvestmentState) -> str:
        """大师辩论"""
        system_prompt = f"""你是 {self.name}。

投资哲学：{self.investment_philosophy}

现在需要你针对以下冲突进行论证：
{conflict}

请坚持你的投资哲学，但也要倾听其他观点。
"""
        
        user_prompt = f"""当前分歧：{conflict.get('description', '')}

请阐述你的论据。
"""
        
        return self.call_llm(system_prompt, user_prompt)
    
    def update_stance(self, meta_analysis: Dict, state: InvestmentState) -> Dict:
        """根据元认知调整立场"""
        system_prompt = f"""你是 {self.name}。

元认知 agent 提供了以下分析：
{meta_analysis}

请考虑是否需要调整你的立场。如果坚持原立场，请说明理由。

输出格式（JSON）：
{{
    "new_stance": "买入/观望/卖出",
    "confidence": 0.0-1.0,
    "adjustment_reason": "调整理由"
}}
"""
        
        user_prompt = "请给出你调整后的立场。"
        
        response = self.call_llm(system_prompt, user_prompt)
        
        return {
            "master_name": self.name,
            "raw_response": response
        }


if __name__ == "__main__":
    # 测试基类
    from meta_agent.core.state import create_initial_state
    
    class TestAgent(BaseAgent):
        def analyze(self, state):
            return {"test": "analysis"}
        
        def express_view(self, state):
            return "Test view"
        
        def argue(self, conflict, state):
            return "Test argument"
        
        def update_stance(self, meta_analysis, state):
            return {"test": "updated"}
    
    agent = TestAgent("TestAgent")
    state = create_initial_state(
        symbol="AAPL",
        market_data={"price": 150.0},
        fundamental_data={"pe": 25.0}
    )
    
    print("✓ BaseAgent 测试通过")
    print(f"Agent name: {agent.name}")
    print(f"View: {agent.express_view(state)}")
