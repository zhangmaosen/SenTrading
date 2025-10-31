"""
基本连接测试
"""

import requests
from urllib.parse import urlencode

BASE_URL = "http://localhost:8888"

print("=" * 70)
print("Searxng 基本连接测试")
print("=" * 70)
print()

# 测试 1: 主页连接
print("测试 1: 连接到主页")
try:
    response = requests.get(f"{BASE_URL}/", timeout=5, verify=False)
    print(f"  状态码: {response.status_code}")
    print(f"  内容长度: {len(response.text)} 字节")
    if response.status_code == 200:
        print("  ✓ 连接成功")
    else:
        print("  ✗ 状态码非 200")
except Exception as e:
    print(f"  ✗ 连接失败: {e}")
    exit(1)

print()

# 测试 2: GET 请求搜索 (无 User-Agent)
print("测试 2: GET 搜索请求 (无 User-Agent)")
try:
    params = {
        "q": "test",
        "categories": "general",
        "format": "json"
    }
    response = requests.get(
        f"{BASE_URL}/search",
        params=params,
        timeout=5,
        verify=False
    )
    print(f"  状态码: {response.status_code}")
    if response.status_code == 403:
        print("  ✗ 返回 403 Forbidden (可能需要 User-Agent)")
    elif response.status_code == 200:
        print("  ✓ 返回 200")
        try:
            data = response.json()
            results = data.get("results", [])
            print(f"  ✓ 返回 {len(results)} 条搜索结果")
        except:
            print("  ! 返回内容不是 JSON")
    else:
        print(f"  ! 返回其他状态码: {response.status_code}")
except Exception as e:
    print(f"  ✗ 请求失败: {e}")

print()

# 测试 3: GET 请求搜索 (带 User-Agent)
print("测试 3: GET 搜索请求 (带标准 User-Agent)")
try:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    params = {
        "q": "test",
        "categories": "general",
        "format": "json"
    }
    response = requests.get(
        f"{BASE_URL}/search",
        params=params,
        headers=headers,
        timeout=5,
        verify=False
    )
    print(f"  状态码: {response.status_code}")
    if response.status_code == 200:
        print("  ✓ 返回 200")
        try:
            data = response.json()
            results = data.get("results", [])
            print(f"  ✓ 返回 {len(results)} 条搜索结果")
            if len(results) > 0:
                print(f"    第一条: {results[0].get('title', 'N/A')[:50]}")
        except Exception as e:
            print(f"  ! JSON 解析失败: {e}")
    elif response.status_code == 403:
        print("  ✗ 返回 403 Forbidden (即使有 User-Agent)")
    else:
        print(f"  ! 返回状态码: {response.status_code}")
except Exception as e:
    print(f"  ✗ 请求失败: {e}")

print()

# 测试 4: POST 请求搜索
print("测试 4: POST 搜索请求 (带 User-Agent)")
try:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    data = {
        "q": "test",
        "categories": "general",
        "format": "json"
    }
    response = requests.post(
        f"{BASE_URL}/search",
        data=data,
        headers=headers,
        timeout=5,
        verify=False
    )
    print(f"  状态码: {response.status_code}")
    if response.status_code == 200:
        print("  ✓ 返回 200")
        try:
            data_resp = response.json()
            results = data_resp.get("results", [])
            print(f"  ✓ 返回 {len(results)} 条搜索结果")
        except:
            print("  ! JSON 解析失败")
    else:
        print(f"  ! 返回状态码: {response.status_code}")
except Exception as e:
    print(f"  ✗ 请求失败: {e}")

print()
print("=" * 70)
print("测试完成")
print("=" * 70)
