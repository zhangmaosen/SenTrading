"""
Searxng 服务诊断脚本

诊断 Searxng 服务的连接和配置问题。
"""

import requests
import json
from urllib.parse import urlencode

BASE_URL = "http://localhost:8888"

print("=" * 70)
print("Searxng 服务诊断")
print("=" * 70)
print()

# 测试 1: 基本连接
print("测试 1: 基本连接")
try:
    response = requests.get(f"{BASE_URL}/", timeout=5)
    print(f"  主页状态码: {response.status_code}")
    print(f"  内容长度: {len(response.text)} 字节")
except Exception as e:
    print(f"  ✗ 连接失败: {e}")
    exit(1)

print()

# 测试 2: 带 User-Agent 的请求
print("测试 2: 带标准 User-Agent 的请求")
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
try:
    response = requests.get(f"{BASE_URL}/", headers=headers, timeout=5)
    print(f"  状态码: {response.status_code}")
except Exception as e:
    print(f"  ✗ 请求失败: {e}")

print()

# 测试 3: 不同的参数组合
print("测试 3: 搜索请求测试")

test_cases = [
    # 最小参数
    {
        "q": "test",
        "format": "json"
    },
    # 带分类
    {
        "q": "test",
        "categories": "general",
        "format": "json"
    },
    # 带语言
    {
        "q": "test",
        "language": "en",
        "format": "json"
    },
    # 完整参数
    {
        "q": "test",
        "categories": "general",
        "language": "en",
        "pageno": 1,
        "safesearch": 0,
        "format": "json"
    }
]

for i, params in enumerate(test_cases, 1):
    print(f"\n  测试 3.{i}: {params}")
    
    # 不带 User-Agent
    try:
        response = requests.get(
            f"{BASE_URL}/search",
            params=params,
            timeout=5,
            verify=False
        )
        print(f"    不带 UA: {response.status_code}")
        if response.status_code == 403:
            print(f"      403 响应: {response.text[:100]}")
    except Exception as e:
        print(f"    不带 UA: ✗ {e}")
    
    # 带 User-Agent
    try:
        response = requests.get(
            f"{BASE_URL}/search",
            params=params,
            headers=headers,
            timeout=5,
            verify=False
        )
        print(f"    带 UA: {response.status_code}")
        if response.status_code == 200:
            try:
                data = response.json()
                results = data.get("results", [])
                print(f"      ✓ 返回 {len(results)} 条结果")
            except:
                print(f"      响应不是 JSON")
    except Exception as e:
        print(f"    带 UA: ✗ {e}")

print()

# 测试 4: 获取 Searxng 信息
print("测试 4: Searxng 信息端点")
endpoints = [
    "/info",
    "/info/en",
    "/config",
]

for endpoint in endpoints:
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
        print(f"  {endpoint}: {response.status_code}")
    except Exception as e:
        print(f"  {endpoint}: ✗ {e}")

print()
print("=" * 70)
print("诊断完成")
print("=" * 70)
