"""
SenTrading Searxng 模块

多搜索引擎数据获取模块，基于开源的 Searxng 项目。

主要组件:
- SearchClient: 搜索客户端
- ResultParser: 结果解析器
- CacheManager: 缓存管理器
- config: 配置管理
- exceptions: 异常定义
- utils: 工具函数

用法示例:
    from searxng import SearchClient, CacheManager
    
    # 创建客户端
    client = SearchClient()
    
    # 执行搜索
    result = client.search("Apple stock price", categories="news", language="en")
    
    # 处理结果
    for item in result.results:
        print(f"{item.title}: {item.url}")
"""

__version__ = "1.0.0"
__author__ = "SenTrading Team"
__all__ = [
    "SearchClient",
    "ResultParser",
    "CacheManager",
    "SearchResult",
    "SearchResponse",
    "config",
    "exceptions",
    "utils",
]

# 导入主要类
from .client import SearchClient
from .parser import ResultParser, SearchResult, SearchResponse
from .cache import CacheManager
from . import config, exceptions, utils

# 配置日志
import logging

logging.getLogger(__name__).addHandler(logging.NullHandler())
