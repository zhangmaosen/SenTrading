"""
测试 general 分类搜索 - 中美最新会晤
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from searxng import SearchClient
from searxng.html_parser import extract_search_results

def test_general_search():
    """测试 general 分类搜索"""
    
    print("=" * 80)
    print("Searxng 搜索测试: general 分类")
    print("=" * 80)
    print()
    
    # 初始化客户端
    client = SearchClient()
    
    # 搜索参数
    query = "china us apec"
    category = "general"
    language = "en"
    
    print(f"搜索参数:")
    print(f"  查询词: {query}")
    print(f"  分类: {category}")
    print(f"  语言: {language}")
    print()
    
    try:
        print("✓ 执行搜索...")
        
        # 执行搜索 - 返回 HTML
        html_response = client.search(
            query=query,
            categories=category,
            language=language
        )
        
        # 解析 HTML 获取结果
        parsed = extract_search_results(html_response)
        results = parsed["results"]
        stats = parsed["stats"]
        
        print("✓ 成功获取和解析结果")
        print(f"✓ 搜索结果数: {len(results)} 条")
        if stats["total_results"]:
            print(f"✓ 总结果数: {stats['total_results']:,} 条")
        if stats["execution_time"]:
            print(f"✓ 执行时间: {stats['execution_time']:.3f} 秒")
        
        # 检查是否有结果
        if len(results) > 0:
            print("✓ 成功提取搜索结果")
            
            print()
            print("=" * 80)
            print("搜索结果详情 (前 10 条)")
            print("=" * 80)
            
            for i, result in enumerate(results[:10], 1):
                print()
                print(f"[{i}] {result['title']}")
                print(f"    URL: {result['url']}")
                print(f"    引擎: {result['engine']}")
                if result['publish_date']:
                    print(f"    发布时间: {result['publish_date']}")
                if result['content']:
                    content_preview = result['content'][:100]
                    print(f"    摘要: {content_preview}...")
            
            print()
            print("✓ 测试成功！")
            return True
        else:
            print("✗ 未能提取搜索结果")
            return False
            
    except Exception as e:
        print(f"✗ 搜索失败: {type(e).__name__}")
        print(f"  详情: {str(e)[:200]}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_general_search()
    sys.exit(0 if success else 1)

