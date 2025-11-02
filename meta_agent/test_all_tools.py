"""
全面测试所有8个数据工具
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from meta_agent.tools.data_tools import ALL_TOOLS


def test_all_tools():
    """测试所有8个工具"""
    print("\n" + "="*70)
    print("全面工具测试 - AAPL")
    print("="*70 + "\n")
    
    symbol = "AAPL"
    results = {}
    
    for i, tool in enumerate(ALL_TOOLS, 1):
        tool_name = tool.name
        print(f"{i}. 测试 {tool_name}...")
        
        try:
            # 根据工具调整参数
            if "balance" in tool_name or "cashflow" in tool_name or "income" in tool_name:
                result = tool.invoke({"symbol": symbol, "period": "quarterly"})
            elif "news" in tool_name:
                result = tool.invoke({"symbol": symbol, "days_back": 7})
            elif "indicators" in tool_name:
                result = tool.invoke({"symbol": symbol, "indicator": "rsi_30", "window": 30})
            else:
                result = tool.invoke({"symbol": symbol})
            
            results[tool_name] = {
                "status": "✅ 成功",
                "size": len(str(result)),
                "preview": str(result)[:100]
            }
            print(f"   ✅ 成功 - {len(str(result))} 字符")
            print(f"   预览: {str(result)[:80]}...")
            
        except Exception as e:
            results[tool_name] = {
                "status": "❌ 失败",
                "error": str(e)
            }
            print(f"   ❌ 失败: {e}")
        
        print()
    
    # 统计
    success_count = sum(1 for r in results.values() if "成功" in r["status"])
    print("="*70)
    print(f"测试完成: {success_count}/{len(ALL_TOOLS)} 个工具成功")
    print("="*70)
    
    return results


if __name__ == "__main__":
    try:
        results = test_all_tools()
        
        print("\n📊 工具状态摘要:\n")
        for tool_name, info in results.items():
            print(f"{info['status']} {tool_name}")
            if "成功" in info["status"]:
                print(f"     数据量: {info['size']} 字符")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
