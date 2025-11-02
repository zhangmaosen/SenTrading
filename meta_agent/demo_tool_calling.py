"""
LangGraph Tool Calling 演示脚本
演示 Agent 如何使用工具动态获取投资数据并进行分析
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from meta_agent.core.graph import run_investment_analysis
import json


def demo_basic_tool_calling():
    """演示基础的工具调用能力"""
    print("\n" + "="*80)
    print("演示 1: 基础工具调用 - 获取 AAPL 基本面数据")
    print("="*80 + "\n")
    
    result = run_investment_analysis(
        symbol="AAPL",
        analysis_type="fundamental"
    )
    
    print("\n📊 收集的数据类型:")
    for tool_name in result["collected_data"].keys():
        print(f"  ✓ {tool_name}")
    
    print("\n📝 最终分析:")
    print(result["final_analysis"][:500] + "...")


def demo_comprehensive_analysis():
    """演示综合分析"""
    print("\n" + "="*80)
    print("演示 2: 综合分析 - TSLA 全方位数据收集")
    print("="*80 + "\n")
    
    result = run_investment_analysis(
        symbol="TSLA",
        analysis_type="comprehensive"
    )
    
    print("\n📊 收集的数据类型:")
    for tool_name in result["collected_data"].keys():
        print(f"  ✓ {tool_name}")
    
    print("\n📝 最终分析:")
    try:
        analysis = json.loads(result["final_analysis"])
        print(f"  观点: {analysis.get('stance', 'N/A')}")
        print(f"  信心: {analysis.get('confidence', 0):.1%}")
        print(f"  理由: {analysis.get('rationale', 'N/A')[:200]}...")
    except:
        print(result["final_analysis"][:500] + "...")


def demo_technical_analysis():
    """演示技术分析"""
    print("\n" + "="*80)
    print("演示 3: 技术分析 - NVDA 价格和指标")
    print("="*80 + "\n")
    
    result = run_investment_analysis(
        symbol="NVDA",
        analysis_type="technical"
    )
    
    print("\n📊 收集的数据类型:")
    for tool_name in result["collected_data"].keys():
        print(f"  ✓ {tool_name}")
    
    print("\n📝 最终分析:")
    print(result["final_analysis"][:500] + "...")


if __name__ == "__main__":
    print("\n" + "🎯"*40)
    print("LangGraph Tool Calling 能力演示")
    print("🎯"*40)
    
    try:
        # 演示 1: 基础工具调用
        demo_basic_tool_calling()
        
        # 演示 2: 综合分析
        demo_comprehensive_analysis()
        
        # 演示 3: 技术分析
        demo_technical_analysis()
        
        print("\n" + "="*80)
        print("✅ 所有演示完成！")
        print("="*80)
        
        print("""
💡 关键特性：
1. ✅ Agent 自动决定需要调用哪些工具
2. ✅ 基于 dataflows/ 的真实数据源
3. ✅ LangGraph 管理工作流状态
4. ✅ 支持多轮工具调用和数据收集
5. ✅ 最终基于收集数据生成综合分析

🔧 技术栈：
- LangGraph: 工作流编排
- LangChain Tools: 工具定义
- Ollama qwen3:30b: LLM 推理
- dataflows: 数据获取

📚 下一步建议：
1. 集成到 MasterAgent 的 analyze() 方法
2. 添加更多专业化工具（如行业分析、竞争对手比较）
3. 实现工具调用的并行化
4. 添加工具调用缓存机制
        """)
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
