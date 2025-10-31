"""
Searxng 模块快速验证脚本

验证模块的基本功能是否正常。
"""

import sys
import json
from pathlib import Path

# 添加项目根目录到路径，以便导入 searxng 模块
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from searxng import SearchClient, CacheManager, config
from searxng.parser import SearchResult, SearchResponse


def test_imports():
    """测试导入"""
    print("✓ 测试导入...")
    try:
        from searxng import SearchClient, CacheManager, ResultParser
        from searxng.config import CATEGORIES, LANGUAGES
        from searxng.exceptions import SearchxngException
        from searxng.utils import encode_query, generate_cache_key
        print("  ✓ 所有导入成功")
        return True
    except Exception as e:
        print(f"  ✗ 导入失败: {e}")
        return False


def test_config():
    """测试配置"""
    print("✓ 测试配置...")
    try:
        assert len(config.CATEGORIES) > 0, "CATEGORIES 为空"
        assert len(config.LANGUAGES) > 0, "LANGUAGES 为空"
        assert len(config.TIME_RANGES) > 0, "TIME_RANGES 为空"
        
        # 测试验证函数
        assert config.validate_category("general"), "分类验证失败"
        assert config.validate_language("en"), "语言验证失败"
        assert config.validate_time_range("day"), "时间范围验证失败"
        
        print(f"  ✓ 配置正常")
        print(f"    - 支持分类: {len(config.CATEGORIES)} 个")
        print(f"    - 支持语言: {len(config.LANGUAGES)} 个")
        print(f"    - 时间范围: {len(config.TIME_RANGES)} 个")
        return True
    except AssertionError as e:
        print(f"  ✗ 配置测试失败: {e}")
        return False


def test_client_init():
    """测试客户端初始化"""
    print("✓ 测试客户端初始化...")
    try:
        client = SearchClient()
        
        categories = client.get_categories()
        languages = client.get_languages()
        
        assert len(categories) > 0, "无法获取分类"
        assert len(languages) > 0, "无法获取语言"
        
        print(f"  ✓ 客户端初始化成功")
        print(f"    - 服务地址: {client.base_url}")
        print(f"    - 超时时间: {client.timeout}s")
        print(f"    - 支持分类: {', '.join(categories[:5])}...")
        
        return True
    except Exception as e:
        print(f"  ✗ 客户端初始化失败: {e}")
        return False


def test_cache_init():
    """测试缓存初始化"""
    print("✓ 测试缓存初始化...")
    try:
        cache = CacheManager()
        
        status = cache.get_status()
        
        assert cache.cache_dir.exists(), "缓存目录不存在"
        
        print(f"  ✓ 缓存初始化成功")
        print(f"    - 缓存目录: {cache.cache_dir}")
        print(f"    - TTL: {cache.ttl}s")
        print(f"    - 最大条目: {cache.max_size}")
        
        return True
    except Exception as e:
        print(f"  ✗ 缓存初始化失败: {e}")
        return False


def test_data_structures():
    """测试数据结构"""
    print("✓ 测试数据结构...")
    try:
        # 测试 SearchResult
        result = SearchResult(
            title="Test Title",
            url="https://example.com",
            content="Test content",
            engine="google",
            publish_date="2024-01-15",
        )
        
        result_dict = result.to_dict()
        assert "title" in result_dict, "SearchResult to_dict 失败"
        
        # 测试 SearchResponse
        response = SearchResponse(
            query="test",
            total_results=100,
            results=[result],
            execution_time=0.5,
            engines_used=["google"],
        )
        
        response_dict = response.to_dict()
        assert response.result_count == 1, "SearchResponse 结果计数失败"
        
        print(f"  ✓ 数据结构正常")
        print(f"    - SearchResult: {len(result_dict)} 个字段")
        print(f"    - SearchResponse: {len(response_dict)} 个字段")
        
        return True
    except Exception as e:
        print(f"  ✗ 数据结构测试失败: {e}")
        return False


def test_utils():
    """测试工具函数"""
    print("✓ 测试工具函数...")
    try:
        from searxng.utils import (
            encode_query, decode_query, generate_cache_key,
            sanitize_text, deduplicate_list, parse_datetime
        )
        
        # 测试编码
        encoded = encode_query("hello world")
        assert encoded, "编码失败"
        
        # 测试解码
        decoded = decode_query(encoded)
        assert "hello" in decoded, "解码失败"
        
        # 测试缓存键生成
        key = generate_cache_key("test query", "news", "en")
        assert len(key) == 32, "缓存键长度不正确"  # MD5 哈希
        
        # 测试文本清理
        cleaned = sanitize_text("hello   world  ")
        assert cleaned == "hello world", "文本清理失败"
        
        # 测试去重
        items = [
            {"url": "http://a.com"},
            {"url": "http://b.com"},
            {"url": "http://a.com"},
        ]
        deduplicated = deduplicate_list(items, key="url")
        assert len(deduplicated) == 2, "去重失败"
        
        print(f"  ✓ 工具函数正常")
        print(f"    - encode_query: ✓")
        print(f"    - generate_cache_key: ✓")
        print(f"    - sanitize_text: ✓")
        print(f"    - deduplicate_list: ✓")
        
        return True
    except Exception as e:
        print(f"  ✗ 工具函数测试失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("Searxng 模块快速验证")
    print("=" * 60)
    print()
    
    tests = [
        test_imports,
        test_config,
        test_client_init,
        test_cache_init,
        test_data_structures,
        test_utils,
    ]
    
    results = []
    for test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"✗ {test_func.__name__} 异常: {e}")
            results.append(False)
        print()
    
    # 总结
    print("=" * 60)
    print(f"测试结果: {sum(results)}/{len(results)} 通过")
    print("=" * 60)
    
    return all(results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
