"""
Searxng 模块功能测试

测试实际的搜索功能、缓存、错误处理等。
"""

import sys
import time
import json
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径，以便导入 searxng 模块
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from searxng import SearchClient, CacheManager, config
from searxng.parser import ResultParser
from searxng.exceptions import SearchxngException


class FunctionalTests:
    """功能测试类"""
    
    def __init__(self):
        self.client = SearchClient()
        self.cache = CacheManager()
        self.passed = 0
        self.failed = 0
        self.test_query = "Python programming"
        self.test_category = "general"
        self.test_language = "en"
    
    def log_test(self, name, status, message=""):
        """记录测试结果"""
        if status:
            print(f"  ✓ {name}")
            self.passed += 1
        else:
            print(f"  ✗ {name}")
            if message:
                print(f"    错误: {message}")
            self.failed += 1
    
    def test_01_health_check(self):
        """测试 1: 健康检查"""
        print("\n测试 1: 服务健康检查")
        try:
            result = self.client.health_check()
            self.log_test("健康检查", result, "服务不可用" if not result else "")
            if result:
                status = self.client.get_status()
                print(f"    服务状态: {status}")
        except Exception as e:
            self.log_test("健康检查", False, str(e))
    
    def test_02_search_basic(self):
        """测试 2: 基础搜索"""
        print("\n测试 2: 基础搜索")
        try:
            result = self.client.search(
                query=self.test_query,
                categories=self.test_category,
                language=self.test_language
            )
            
            success = (
                result is not None and
                len(result.results) > 0 and
                result.total_results > 0
            )
            
            self.log_test(
                f"搜索 '{self.test_query}'",
                success,
                f"返回 {len(result.results) if result else 0} 条结果"
            )
            
            if result and len(result.results) > 0:
                print(f"    总结果数: {result.total_results}")
                print(f"    执行时间: {result.execution_time:.2f}s")
                print(f"    使用引擎: {', '.join(result.engines_used)}")
                print(f"    返回条数: {len(result.results)}")
                
                # 显示第一条结果
                first = result.results[0]
                print(f"    第一条结果:")
                print(f"      标题: {first.title[:50]}...")
                print(f"      链接: {first.url}")
                print(f"      引擎: {first.engine}")
        
        except Exception as e:
            self.log_test("基础搜索", False, str(e))
    
    def test_03_search_news(self):
        """测试 3: 新闻搜索"""
        print("\n测试 3: 新闻搜索")
        try:
            result = self.client.search_news(
                query="AI technology",
                language="en"
            )
            
            success = (
                result is not None and
                len(result.results) > 0
            )
            
            self.log_test(
                "新闻搜索",
                success,
                f"返回 {len(result.results) if result else 0} 条结果"
            )
            
            if result and len(result.results) > 0:
                print(f"    返回条数: {len(result.results)}")
                # 检查是否有发布时间
                with_dates = sum(1 for r in result.results if r.publish_date)
                print(f"    有发布时间的: {with_dates}/{len(result.results)}")
        
        except Exception as e:
            self.log_test("新闻搜索", False, str(e))
    
    def test_04_search_images(self):
        """测试 4: 图片搜索"""
        print("\n测试 4: 图片搜索")
        try:
            result = self.client.search_images(query="cat")
            
            success = (
                result is not None and
                len(result.results) > 0
            )
            
            self.log_test(
                "图片搜索",
                success,
                f"返回 {len(result.results) if result else 0} 条结果"
            )
            
            if result and len(result.results) > 0:
                # 检查是否有图片 URL
                with_images = sum(1 for r in result.results if r.image_url)
                print(f"    有图片 URL 的: {with_images}/{len(result.results)}")
        
        except Exception as e:
            self.log_test("图片搜索", False, str(e))
    
    def test_05_cache_set_get(self):
        """测试 5: 缓存设置和获取"""
        print("\n测试 5: 缓存操作")
        try:
            # 首先进行一次搜索
            result = self.client.search(
                query="cache test",
                categories="general",
                language="en"
            )
            
            if result:
                # 生成缓存键
                cache_key = CacheManager.generate_key(
                    "cache test",
                    "general",
                    "en"
                )
                
                # 存入缓存
                self.cache.set(cache_key, result)
                
                # 从缓存获取
                cached = self.cache.get(cache_key)
                
                success = (
                    cached is not None and
                    cached.query == result.query and
                    len(cached.results) == len(result.results)
                )
                
                self.log_test("缓存设置和获取", success)
                
                if success:
                    cache_status = self.cache.get_status()
                    print(f"    缓存状态: {cache_status}")
            else:
                self.log_test("缓存设置和获取", False, "搜索返回为空")
        
        except Exception as e:
            self.log_test("缓存设置和获取", False, str(e))
    
    def test_06_cache_ttl(self):
        """测试 6: 缓存 TTL 过期"""
        print("\n测试 6: 缓存 TTL 验证")
        try:
            # 创建一个 TTL 为 2 秒的缓存
            short_cache = CacheManager(ttl=2, max_size=10)
            
            result = self.client.search(
                query="ttl test",
                categories="general",
                language="en"
            )
            
            if result:
                cache_key = CacheManager.generate_key(
                    "ttl test",
                    "general",
                    "en"
                )
                
                short_cache.set(cache_key, result)
                
                # 立即获取应该成功
                cached_fresh = short_cache.get(cache_key)
                fresh_ok = cached_fresh is not None
                
                print(f"    设置后立即获取: {'✓' if fresh_ok else '✗'}")
                
                # 等待 TTL 过期
                print(f"    等待 TTL 过期 (3 秒)...")
                time.sleep(3)
                
                # 再次获取应该失败（过期）
                cached_expired = short_cache.get(cache_key)
                expired_ok = cached_expired is None
                
                print(f"    TTL 过期后获取: {'✓ 返回 None（正常）' if expired_ok else '✗ 仍返回结果（异常）'}")
                
                self.log_test("缓存 TTL 验证", fresh_ok and expired_ok)
            else:
                self.log_test("缓存 TTL 验证", False, "搜索返回为空")
        
        except Exception as e:
            self.log_test("缓存 TTL 验证", False, str(e))
    
    def test_07_parameter_validation(self):
        """测试 7: 参数验证"""
        print("\n测试 7: 参数验证")
        
        # 测试有效参数
        try:
            result = self.client.search(
                query="test",
                categories="news",
                language="zh"
            )
            self.log_test("有效参数搜索", result is not None)
        except Exception as e:
            self.log_test("有效参数搜索", False, str(e))
        
        # 测试无效分类
        try:
            result = self.client.search(
                query="test",
                categories="invalid_category"
            )
            self.log_test("无效分类拒绝", False, "应该抛出异常但没有")
        except Exception as e:
            self.log_test("无效分类拒绝", "InvalidCategoryError" in str(type(e).__name__))
        
        # 测试无效语言
        try:
            result = self.client.search(
                query="test",
                language="invalid_lang"
            )
            self.log_test("无效语言拒绝", False, "应该抛出异常但没有")
        except Exception as e:
            self.log_test("无效语言拒绝", "InvalidLanguageError" in str(type(e).__name__))
    
    def test_08_response_parsing(self):
        """测试 8: 响应解析"""
        print("\n测试 8: 响应解析")
        try:
            result = self.client.search(
                query="parsing test",
                categories="general"
            )
            
            if result and len(result.results) > 0:
                # 检查每条结果都有必要字段
                all_valid = all(
                    r.title and r.url and r.engine
                    for r in result.results
                )
                
                self.log_test("结果字段验证", all_valid)
                
                # 检查是否能转换为字典
                first_result = result.results[0]
                result_dict = first_result.to_dict()
                
                dict_ok = isinstance(result_dict, dict) and "title" in result_dict
                self.log_test("结果序列化", dict_ok)
                
                # 检查 SearchResponse 序列化
                response_dict = result.to_dict()
                response_ok = isinstance(response_dict, dict) and "results" in response_dict
                self.log_test("响应序列化", response_ok)
            else:
                self.log_test("响应解析", False, "搜索返回为空")
        
        except Exception as e:
            self.log_test("响应解析", False, str(e))
    
    def test_09_multiple_languages(self):
        """测试 9: 多语言搜索"""
        print("\n测试 9: 多语言搜索")
        
        languages = ["en", "zh", "es", "fr"]
        success_count = 0
        
        for lang in languages:
            try:
                result = self.client.search(
                    query="test",
                    language=lang
                )
                if result and len(result.results) > 0:
                    print(f"    {lang}: ✓ ({len(result.results)} 条)")
                    success_count += 1
                else:
                    print(f"    {lang}: ✗ (无结果)")
            except Exception as e:
                print(f"    {lang}: ✗ ({str(e)[:40]}...)")
        
        self.log_test(f"多语言支持 ({success_count}/{len(languages)})", success_count > 0)
    
    def test_10_error_handling(self):
        """测试 10: 错误处理"""
        print("\n测试 10: 错误处理")
        
        # 测试空查询
        try:
            result = self.client.search(query="")
            self.log_test("空查询拒绝", False, "应该拒绝空查询")
        except Exception:
            self.log_test("空查询拒绝", True)
        
        # 测试超长查询
        try:
            long_query = "a" * 5000
            result = self.client.search(query=long_query)
            self.log_test("超长查询拒绝", False, "应该拒绝超长查询")
        except Exception:
            self.log_test("超长查询拒绝", True)
        
        # 测试无效 pageno
        try:
            result = self.client.search(
                query="test",
                pageno=0
            )
            self.log_test("无效页码拒绝", False, "应该拒绝页码 0")
        except Exception:
            self.log_test("无效页码拒绝", True)
    
    def run_all(self):
        """运行所有测试"""
        print("=" * 70)
        print("Searxng 模块功能测试")
        print("=" * 70)
        print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"服务地址: {self.client.base_url}")
        print()
        
        tests = [
            self.test_01_health_check,
            self.test_02_search_basic,
            self.test_03_search_news,
            self.test_04_search_images,
            self.test_05_cache_set_get,
            self.test_06_cache_ttl,
            self.test_07_parameter_validation,
            self.test_08_response_parsing,
            self.test_09_multiple_languages,
            self.test_10_error_handling,
        ]
        
        for test_func in tests:
            try:
                test_func()
            except Exception as e:
                print(f"  ✗ 测试异常: {e}")
                self.failed += 1
        
        # 总结
        total = self.passed + self.failed
        print()
        print("=" * 70)
        print(f"测试完成: {self.passed}/{total} 通过，{self.failed}/{total} 失败")
        print(f"成功率: {(self.passed/total*100):.1f}%")
        print("=" * 70)
        
        return self.failed == 0


if __name__ == "__main__":
    tester = FunctionalTests()
    success = tester.run_all()
    sys.exit(0 if success else 1)
