"""
完整搜索 + 内容爬取 + 数据保存测试

演示：
1. 执行搜索获得结果列表
2. 为每个结果获取网页正文内容
3. 将结果保存到多种格式的文件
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

def test_search_and_crawl():
    """测试搜索并爬取内容"""
    
    print("=" * 80)
    print("Searxng 搜索 + 内容爬取测试")
    print("=" * 80)
    print()
    
    # ========== 第一步：执行搜索 ==========
    print("第一步：执行搜索")
    print("-" * 80)
    
    client = SearchClient()
    query = "china us apec korean"
    category = "general"
    language = "en"
    
    print(f"搜索参数: {query} (分类: {category}, 语言: {language})")
    print()
    
    try:
        html_response = client.search(
            query=query,
            categories=category,
            language=language
        )
        print("✓ 获取搜索结果 HTML")
        
        # 解析结果
        parsed = extract_search_results(html_response)
        results = parsed["results"]
        
        print(f"✓ 解析得到 {len(results)} 条搜索结果")
        print()
        
        # ========== 第二步：爬取内容 ==========
        print("第二步：爬取搜索结果的网页内容")
        print("-" * 80)
        print()
        
        # 只爬取前 3 个结果以节省时间
        results_subset = results[:3]
        
        print(f"即将爬取 {len(results_subset)} 个网页的内容...")
        print("(每个请求间隔 1 秒)")
        print()
        
        enriched_results = enrich_search_results(results_subset, crawl=True, delay=1.0)
        
        print()
        print("=" * 80)
        print("搜索结果详情 (含网页内容)")
        print("=" * 80)
        
        for i, result in enumerate(enriched_results, 1):
            print()
            print(f"[{i}] {result['title']}")
            print(f"    URL: {result['url']}")
            print(f"    引擎: {result['engine']}")
            
            if result['publish_date']:
                print(f"    发布时间: {result['publish_date']}")
            
            if result['content']:
                content_preview = result['content'][:100]
                print(f"    摘要: {content_preview}...")
            
            if result['page_content']:
                page_content_preview = result['page_content'][:200]
                print(f"    页面内容: {page_content_preview}...")
            else:
                print(f"    页面内容: [获取失败或为空]")
        
        print()
        print("=" * 80)
        print("第三步：保存数据到文件")
        print("-" * 80)
        print()
        
        # 初始化存储管理器
        storage = DataStorageManager("output")
        
        # 保存所有格式
        print("即将保存数据到以下格式:")
        print("  - JSON (结构化数据)")
        print("  - CSV (表格数据)")
        print("  - Markdown (格式化文档)")
        print("  - TXT (纯文本)")
        print()
        
        saved_files = storage.save_all_formats(
            enriched_results,
            query=query,
            basename="search_results"
        )
        
        print("✓ 数据已保存:")
        for fmt, filepath in saved_files.items():
            file_size = filepath.stat().st_size if filepath.exists() else 0
            print(f"  - {fmt:10s}: {filepath.name} ({file_size:,} 字节)")
        
        print()
        print("=" * 80)
        print("✓ 测试成功！")
        print("=" * 80)
        return True
        
    except Exception as e:
        print(f"✗ 测试失败: {type(e).__name__}")
        print(f"  详情: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_search_and_crawl()
    sys.exit(0 if success else 1)
