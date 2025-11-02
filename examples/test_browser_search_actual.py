#!/usr/bin/env python3
"""
实际的浏览器搜索功能测试
测试真实的 Google 搜索任务：去年关于霸王茶姬的新闻
"""

import sys
import os
from datetime import datetime, timedelta
import asyncio
import json

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.browser_search_tools import get_browser_google_search


async def test_bawang_chaiji_search():
    """测试搜索霸王茶姬相关新闻"""
    
    print("\n" + "="*80)
    print("  浏览器搜索实际测试")
    print("="*80)
    
    # 设置搜索时间范围：去年
    today = datetime.now()
    last_year_start = (today - timedelta(days=365)).date()
    last_year_end = (today - timedelta(days=1)).date()
    
    print(f"\n📅 搜索时间范围: {last_year_start} 到 {last_year_end}")
    print(f"🔍 搜索关键词: 霸王茶姬 新闻")
    print(f"⏳ 最大结果数: 10")
    
    try:
        print("\n⏳ 正在执行搜索任务（可能需要 30-60 秒）...\n")
        
        result = await get_browser_google_search(
            query="霸王茶姬 新闻",
            start_date=str(last_year_start),
            end_date=str(last_year_end),
            max_results=10
        )
        
        print("\n" + "="*80)
        print("  搜索结果")
        print("="*80)
        
        if not result:
            print("❌ 未获取到任何搜索结果")
            return
        
        # 处理结构化的 JSON 响应
        print(f"\n📊 搜索状态: {result.get('status', 'unknown')}")
        print(f"🔍 查询词: {result.get('query')}")
        print(f"📅 时间范围: {result.get('start_date')} 到 {result.get('end_date')}")
        print(f"⏱️ 时间戳: {result.get('timestamp')}")
        print(f"🤖 模型: {result.get('model')}")
        print(f"📍 提供商: {result.get('provider')}")
        
        if result['status'] == 'error':
            print(f"\n❌ 错误: {result.get('error')}")
            return
        
        # 获取搜索结果
        results_content = result.get('results')
        if not results_content:
            print("❌ 未获取到任何搜索结果")
            return
        
        print(f"\n✓ 搜索完成！")
        print(f"\n{'─'*80}")
        print("搜索结果内容:")
        print(f"{'─'*80}\n")
        print(results_content)
        
        # 保存结果到文件
        output_file = "examples/test_results/browser_search_bawang_chaiji.json"
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 准备可序列化的结果
        serializable_result = {
            "status": result.get("status"),
            "query": result.get("query"),
            "start_date": result.get("start_date"),
            "end_date": result.get("end_date"),
            "timestamp": result.get("timestamp"),
            "model": result.get("model"),
            "provider": result.get("provider"),
            "error": result.get("error"),
            "results": str(result.get("results")) if result.get("results") else None
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_result, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 结果已保存到: {output_file}")
        
    except Exception as e:
        print(f"\n❌ 搜索失败: {type(e).__name__}")
        print(f"   错误信息: {str(e)}")
        import traceback
        print("\n详细错误信息:")
        print(traceback.format_exc())


if __name__ == "__main__":
    print("\n" + "="*80)
    print("  浏览器搜索功能实际测试")
    print("  Test: 搜索去年关于霸王茶姬的新闻")
    print("="*80)
    
    # 运行异步任务
    asyncio.run(test_bawang_chaiji_search())
    
    print("\n" + "="*80)
    print("  测试完成")
    print("="*80 + "\n")
