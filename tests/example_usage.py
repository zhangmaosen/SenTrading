"""
SenTrading Searxng 模块 - 完整使用示例

演示如何使用搜索、爬取、存储模块进行数据采集。
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from searxng import SearchClient
from searxng.html_parser import extract_search_results
from searxng.crawler import enrich_search_results
from searxng.storage import DataStorageManager


def example_simple_search():
    """简单搜索示例"""
    print("\n" + "=" * 80)
    print("示例 1: 简单搜索")
    print("=" * 80 + "\n")
    
    client = SearchClient()
    
    # 执行搜索
    html = client.search(
        query="Python 数据处理",
        categories="general",
        language="zh"
    )
    
    # 解析结果
    parsed = extract_search_results(html)
    results = parsed["results"]
    
    print(f"搜索 'Python 数据处理' 得到 {len(results)} 条结果\n")
    
    # 显示前 3 条
    for i, result in enumerate(results[:3], 1):
        print(f"[{i}] {result['title']}")
        print(f"    URL: {result['url']}")
        print(f"    引擎: {result['engine']}\n")


def example_search_with_content():
    """带内容爬取的搜索示例"""
    print("\n" + "=" * 80)
    print("示例 2: 搜索 + 爬取内容")
    print("=" * 80 + "\n")
    
    client = SearchClient()
    
    # 执行搜索
    html = client.search(
        query="AI 技术发展",
        categories="general",
        language="zh"
    )
    
    # 解析结果
    parsed = extract_search_results(html)
    results = parsed["results"][:2]  # 只爬取前 2 个
    
    print(f"搜索 'AI 技术发展'，将爬取前 2 个结果的内容\n")
    
    # 爬取内容
    enriched = enrich_search_results(results, crawl=True, delay=1.0)
    
    for i, result in enumerate(enriched, 1):
        print(f"[{i}] {result['title']}")
        print(f"    URL: {result['url']}")
        
        if result['page_content']:
            preview = result['page_content'][:150]
            print(f"    内容: {preview}...\n")


def example_full_workflow():
    """完整工作流示例：搜索 → 爬取 → 保存"""
    print("\n" + "=" * 80)
    print("示例 3: 完整工作流（搜索 → 爬取 → 保存）")
    print("=" * 80 + "\n")
    
    # 第一步：搜索
    client = SearchClient()
    query = "机器学习应用"
    
    print(f"步骤 1: 搜索 '{query}'...\n")
    
    html = client.search(
        query=query,
        categories="general",
        language="zh"
    )
    
    parsed = extract_search_results(html)
    results = parsed["results"][:3]
    
    print(f"✓ 找到 {len(results)} 条结果\n")
    
    # 第二步：爬取内容
    print("步骤 2: 爬取网页内容...\n")
    
    enriched = enrich_search_results(results, crawl=True, delay=0.5)
    
    print(f"✓ 爬取完成\n")
    
    # 第三步：保存数据
    print("步骤 3: 保存数据到文件...\n")
    
    storage = DataStorageManager("output/ml_research")
    
    # 保存单个格式
    json_file = storage.save_json(enriched, "ml_results.json")
    csv_file = storage.save_csv(enriched, "ml_results.csv")
    
    print(f"✓ 已保存:")
    print(f"  - JSON: {json_file}")
    print(f"  - CSV: {csv_file}\n")


def example_batch_search():
    """批量搜索示例"""
    print("\n" + "=" * 80)
    print("示例 4: 批量搜索多个关键词")
    print("=" * 80 + "\n")
    
    queries = [
        "区块链技术",
        "量子计算",
        "生物科技"
    ]
    
    client = SearchClient()
    storage = DataStorageManager("output/batch_search")
    
    all_results = []
    
    for query in queries:
        print(f"搜索: {query}...", end=" ")
        
        html = client.search(
            query=query,
            categories="general",
            language="zh"
        )
        
        parsed = extract_search_results(html)
        results = parsed["results"][:2]  # 每个关键词只取前 2 条
        
        # 添加关键词字段
        for result in results:
            result["query"] = query
        
        all_results.extend(results)
        print(f"✓ {len(results)} 条\n")
    
    # 保存所有结果
    print(f"\n总计: {len(all_results)} 条结果")
    storage.save_all_formats(all_results, basename="batch_results")
    
    print("✓ 已保存到 output/batch_search/")


def example_custom_storage():
    """自定义存储示例"""
    print("\n" + "=" * 80)
    print("示例 5: 自定义存储格式")
    print("=" * 80 + "\n")
    
    client = SearchClient()
    
    html = client.search(
        query="数据科学",
        categories="general",
        language="zh"
    )
    
    parsed = extract_search_results(html)
    results = parsed["results"][:5]
    
    storage = DataStorageManager("output/custom")
    
    # 只保存特定字段的 CSV
    csv_fields = ["title", "url", "engine"]
    storage.save_csv(results, "titles_only.csv", fields=csv_fields)
    
    # 生成 Markdown 报告
    storage.save_markdown(
        results,
        "data_science_report.md",
        query="数据科学"
    )
    
    print("✓ 已保存自定义格式的结果\n")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("SenTrading Searxng 模块 - 完整使用示例")
    print("=" * 80)
    
    try:
        # 运行所有示例
        example_simple_search()
        example_search_with_content()
        example_full_workflow()
        example_batch_search()
        example_custom_storage()
        
        print("\n" + "=" * 80)
        print("✓ 所有示例运行完成！")
        print("=" * 80 + "\n")
        
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
