"""
LangGraph Workflow for Investment Agent with Tool Calling
基于 LangGraph 的投资分析工作流，支持工具调用
"""

import json
import operator
from typing import Annotated, TypedDict, Sequence, List, Dict, Any
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from meta_agent.tools.data_tools import ALL_TOOLS, TOOL_DICT
from meta_agent.utils.llm_provider import get_llm_provider


# ========================================
# State Definition
# ========================================

class AgentState(TypedDict):
    """Agent 工作流状态"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    symbol: str
    analysis_type: str  # "fundamental", "technical", "comprehensive"
    collected_data: Dict[str, Any]
    final_analysis: str


# ========================================
# Agent Node - 决策中心
# ========================================

def create_agent_node(llm_provider, tools):
    """创建 Agent 节点，负责决策和工具调用"""
    
    def agent_node(state: AgentState) -> AgentState:
        """
        Agent 节点：分析当前状态，决定是否需要调用工具
        """
        messages = state["messages"]
        symbol = state.get("symbol", "")
        analysis_type = state.get("analysis_type", "comprehensive")
        
        # 构建系统提示
        system_prompt = f"""你是一个专业的投资分析助手。

当前分析任务：
- 股票代码: {symbol}
- 分析类型: {analysis_type}

你可以使用以下工具获取数据：
1. get_stock_data_tool - 获取价格数据
2. get_fundamentals_tool - 获取基本面数据
3. get_technical_indicators_tool - 获取技术指标
4. get_balance_sheet_tool - 获取资产负债表
5. get_cashflow_tool - 获取现金流量表
6. get_income_statement_tool - 获取利润表
7. get_news_tool - 获取新闻
8. get_insider_transactions_tool - 获取内部人交易

工作流程：
1. 根据分析类型，依次调用需要的工具获取数据
2. 等待所有必要数据收集完成
3. 基于收集的数据进行综合分析
4. 给出投资建议

请按照以下步骤进行：
- 如果还需要数据，调用相应的工具
- 如果数据已足够，给出最终分析结论
"""

        # 准备消息
        conversation = [
            {"role": "system", "content": system_prompt}
        ]
        
        # 添加历史消息
        for msg in messages:
            if isinstance(msg, HumanMessage):
                conversation.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                conversation.append({"role": "assistant", "content": msg.content})
            elif isinstance(msg, ToolMessage):
                # 工具返回的结果
                conversation.append({
                    "role": "user",
                    "content": f"工具 {msg.name} 返回结果:\n{msg.content}"
                })
        
        # 调用 LLM
        response = llm_provider.chat_completion(
            messages=conversation,
            model="qwen3:30b",
            temperature=0.7,
            max_tokens=12800
        )
        
        content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        # 检查是否包含工具调用（简化版：检查是否提到工具名称）
        tool_calls = []
        for tool_name in TOOL_DICT.keys():
            if tool_name in content:
                # 提取工具调用意图
                tool_calls.append({
                    "name": tool_name,
                    "args": {"symbol": symbol}
                })
        
        # 返回更新后的状态
        new_message = AIMessage(content=content)
        
        return {
            "messages": [new_message],
            "symbol": symbol,
            "analysis_type": analysis_type,
            "collected_data": state.get("collected_data", {}),
            "final_analysis": content if not tool_calls else state.get("final_analysis", "")
        }
    
    return agent_node


# ========================================
# Tool Execution Node
# ========================================

def create_tool_executor():
    """创建工具执行节点"""
    
    def tool_executor(state: AgentState) -> AgentState:
        """
        执行工具调用，收集数据
        """
        messages = state["messages"]
        last_message = messages[-1] if messages else None
        
        if not last_message or not isinstance(last_message, AIMessage):
            return state
        
        # 解析需要调用的工具（简化版）
        content = last_message.content
        symbol = state.get("symbol", "")
        collected_data = state.get("collected_data", {})
        
        tool_results = []
        
        # 检测并执行工具调用
        for tool_name, tool_func in TOOL_DICT.items():
            if tool_name in content and tool_name not in collected_data:
                try:
                    print(f"📞 调用工具: {tool_name}({symbol})")
                    
                    # 执行工具
                    if "balance_sheet" in tool_name or "cashflow" in tool_name or "income_statement" in tool_name:
                        result = tool_func.invoke({"symbol": symbol, "period": "annual"})
                    elif "news" in tool_name:
                        result = tool_func.invoke({"symbol": symbol, "limit": 5})
                    elif "indicators" in tool_name:
                        result = tool_func.invoke({"symbol": symbol, "window": 30})
                    else:
                        result = tool_func.invoke({"symbol": symbol})
                    
                    # 保存结果
                    collected_data[tool_name] = result
                    
                    # 创建工具消息
                    tool_msg = ToolMessage(
                        content=str(result)[:500] + "..." if len(str(result)) > 500 else str(result),
                        name=tool_name,
                        tool_call_id=f"call_{tool_name}"
                    )
                    tool_results.append(tool_msg)
                    
                    print(f"✅ {tool_name} 完成")
                    
                except Exception as e:
                    print(f"❌ {tool_name} 失败: {e}")
                    tool_msg = ToolMessage(
                        content=f"工具调用失败: {str(e)}",
                        name=tool_name,
                        tool_call_id=f"call_{tool_name}"
                    )
                    tool_results.append(tool_msg)
        
        return {
            "messages": tool_results,
            "symbol": symbol,
            "analysis_type": state.get("analysis_type"),
            "collected_data": collected_data,
            "final_analysis": state.get("final_analysis", "")
        }
    
    return tool_executor


# ========================================
# Router Function
# ========================================

def should_continue(state: AgentState) -> str:
    """
    决定下一步：继续调用工具 or 结束
    """
    messages = state["messages"]
    last_message = messages[-1] if messages else None
    
    # 如果最后一条消息包含工具名称且该工具还未调用，继续执行工具
    if isinstance(last_message, AIMessage):
        content = last_message.content
        collected_data = state.get("collected_data", {})
        
        for tool_name in TOOL_DICT.keys():
            if tool_name in content and tool_name not in collected_data:
                return "tools"  # 需要调用工具
        
        # 所有工具都已调用，进入最终分析
        return "analyze"
    
    # 如果是工具消息，返回 agent 继续处理
    if isinstance(last_message, ToolMessage):
        return "agent"
    
    return "end"


# ========================================
# Final Analysis Node
# ========================================

def create_analysis_node(llm_provider):
    """创建最终分析节点"""
    
    def analysis_node(state: AgentState) -> AgentState:
        """
        基于收集的数据进行最终分析
        """
        symbol = state.get("symbol", "")
        collected_data = state.get("collected_data", {})
        analysis_type = state.get("analysis_type", "comprehensive")
        
        # 构建数据摘要
        data_summary = f"已收集的数据摘要:\n\n"
        for tool_name, result in collected_data.items():
            data_summary += f"### {tool_name}\n"
            data_summary += f"{str(result)[:300]}...\n\n"
        
        # 构建分析提示
        analysis_prompt = f"""基于收集的数据，对 {symbol} 进行{analysis_type}投资分析。

{data_summary}

请提供：
1. 综合评估（考虑基本面、技术面、市场情绪）
2. 投资建议（买入/持有/卖出）
3. 风险提示
4. 关键数据点

输出格式（JSON）：
{{
    "symbol": "{symbol}",
    "stance": "买入/观望/卖出",
    "confidence": 0.0-1.0,
    "rationale": "详细分析",
    "key_metrics": {{}},
    "risks": [],
    "opportunities": []
}}
"""
        
        response = llm_provider.chat_completion(
            messages=[
                {"role": "system", "content": "你是专业的投资分析师，善于综合多维度数据给出投资建议。"},
                {"role": "user", "content": analysis_prompt}
            ],
            model="qwen3:30b",
            temperature=0.6,
            max_tokens=12800
        )
        
        final_analysis = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        return {
            "messages": [AIMessage(content=final_analysis)],
            "symbol": symbol,
            "analysis_type": analysis_type,
            "collected_data": collected_data,
            "final_analysis": final_analysis
        }
    
    return analysis_node


# ========================================
# Build Graph
# ========================================

def create_investment_graph():
    """
    创建投资分析的 LangGraph 工作流
    """
    # 初始化 LLM
    llm_provider = get_llm_provider(provider="ollama")
    
    # 创建状态图
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("agent", create_agent_node(llm_provider, ALL_TOOLS))
    workflow.add_node("tools", create_tool_executor())
    workflow.add_node("analyze", create_analysis_node(llm_provider))
    
    # 设置入口
    workflow.set_entry_point("agent")
    
    # 添加条件边
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "analyze": "analyze",
            "end": END
        }
    )
    
    # 工具执行后返回 agent
    workflow.add_edge("tools", "agent")
    
    # 分析完成后结束
    workflow.add_edge("analyze", END)
    
    # 编译图
    app = workflow.compile()
    
    return app


# ========================================
# Utility Functions
# ========================================

def run_investment_analysis(symbol: str, analysis_type: str = "comprehensive") -> Dict[str, Any]:
    """
    运行投资分析工作流
    
    Args:
        symbol: 股票代码
        analysis_type: 分析类型 ("fundamental", "technical", "comprehensive")
    
    Returns:
        分析结果字典
    """
    # 创建图
    app = create_investment_graph()
    
    # 初始状态
    initial_state = {
        "messages": [
            HumanMessage(content=f"请对 {symbol} 进行{analysis_type}分析，调用必要的工具获取数据。")
        ],
        "symbol": symbol,
        "analysis_type": analysis_type,
        "collected_data": {},
        "final_analysis": ""
    }
    
    # 运行图
    print(f"\n{'='*70}")
    print(f"🚀 开始分析 {symbol} ({analysis_type})")
    print(f"{'='*70}\n")
    
    final_state = app.invoke(initial_state)
    
    print(f"\n{'='*70}")
    print(f"✅ 分析完成")
    print(f"{'='*70}\n")
    
    return {
        "symbol": symbol,
        "analysis_type": analysis_type,
        "collected_data": final_state.get("collected_data", {}),
        "final_analysis": final_state.get("final_analysis", ""),
        "messages": final_state.get("messages", [])
    }
