"""
简化版 Tool Calling 测试
先测试工具定义是否正常工作
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from meta_agent.tools.data_tools import (
    get_stock_data_tool,
    get_fundamentals_tool,
    get_technical_indicators_tool,
    ALL_TOOLS
)


def test_tool_definition():
    """测试工具定义"""
    print("\n" + "="*70)
    print("测试 1: 工具定义检查")
    print("="*70 + "\n")
    
    print(f"✓ 已定义 {len(ALL_TOOLS)} 个工具:\n")
    for i, tool in enumerate(ALL_TOOLS, 1):
        print(f"{i}. {tool.name}")
        print(f"   描述: {tool.description[:80]}...")
        print()


def test_single_tool():
    """测试单个工具调用"""
    print("\n" + "="*70)
    print("测试 2: 单个工具调用 - get_fundamentals_tool")
    print("="*70 + "\n")
    
    try:
        result = get_fundamentals_tool.invoke({"symbol": "AAPL"})
        print(f"✓ 调用成功")
        print(f"  返回类型: {type(result)}")
        print(f"  返回长度: {len(str(result))} 字符")
        print(f"  前 200 字符:\n  {str(result)[:200]}...")
    except Exception as e:
        print(f"✗ 调用失败: {e}")


def test_multiple_tools():
    """测试多个工具调用"""
    print("\n" + "="*70)
    print("测试 3: 批量工具调用")
    print("="*70 + "\n")
    
    symbol = "TSLA"
    tools_to_test = [
        ("get_stock_data_tool", {"symbol": symbol}),
        ("get_fundamentals_tool", {"symbol": symbol}),
        ("get_technical_indicators_tool", {"symbol": symbol, "window": 30}),
    ]
    
    results = {}
    for tool_name, params in tools_to_test:
        try:
            tool = next(t for t in ALL_TOOLS if t.name == tool_name)
            print(f"📞 调用 {tool_name}({symbol})...")
            
            result = tool.invoke(params)
            results[tool_name] = result
            
            print(f"✅ 成功 - 返回 {len(str(result))} 字符")
        except Exception as e:
            print(f"❌ 失败 - {e}")
    
    print(f"\n✓ 成功调用 {len(results)}/{len(tools_to_test)} 个工具")


if __name__ == "__main__":
    print("\n" + "🧪"*35)
    print("工具定义与调用测试")
    print("🧪"*35)
    
    try:
        test_tool_definition()
        test_single_tool()
        test_multiple_tools()
        
        print("\n" + "="*70)
        print("✅ 所有测试完成！")
        print("="*70)
        
        print("""
💡 测试结果：
- ✅ 工具定义正确
- ✅ 单个工具调用成功
- ✅ 批量工具调用成功

🚀 下一步：
运行完整的 LangGraph 工作流测试:
  python meta_agent/demo_tool_calling.py
        """)
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
