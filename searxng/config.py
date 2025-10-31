"""
Searxng 模块配置管理

定义 Searxng 服务的所有配置参数、常量和验证函数。
"""

import os
from typing import Dict, List, Optional


# ============================================================================
# Searxng 服务配置
# ============================================================================

SEARXNG_BASE_URL: str = os.getenv(
    "SEARXNG_BASE_URL",
    "http://localhost:8888"
)
"""
Searxng 服务地址
默认值: http://localhost:8888
可通过环境变量 SEARXNG_BASE_URL 覆盖
"""

# ============================================================================
# 支持的搜索分类
# ============================================================================

CATEGORIES: Dict[str, str] = {
    "general": "通用搜索",
    "news": "新闻搜索",
    "images": "图片搜索",
    "videos": "视频搜索",
    "social_media": "社交媒体",
    "it": "IT/科技",
    "science": "科学",
    "music": "音乐",
    "map": "地图",
}
"""支持的搜索分类及其描述"""


# ============================================================================
# 支持的语言
# ============================================================================

LANGUAGES: Dict[str, str] = {
    "all": "所有语言",
    "zh": "中文",
    "en": "英文",
    "es": "西班牙语",
    "fr": "法语",
    "de": "德语",
    "it": "意大利语",
    "ja": "日语",
    "ko": "韩语",
    "ru": "俄语",
    "pt": "葡萄牙语",
    "ar": "阿拉伯语",
}
"""支持的语言及其描述"""


# ============================================================================
# 时间范围选项
# ============================================================================

TIME_RANGES: Dict[str, str] = {
    "": "任何时间",
    "day": "过去24小时",
    "week": "过去7天",
    "month": "过去1个月",
    "year": "过去1年",
}
"""时间范围选项及其描述"""


# ============================================================================
# 默认请求参数
# ============================================================================

DEFAULT_PARAMS: Dict[str, any] = {
    "safesearch": 0,  # 0=off, 1=moderate, 2=strict
    "format": "json",  # json 或 xml
    "pageno": 1,  # 页码 (1-based)
}
"""默认请求参数"""


# ============================================================================
# HTTP 请求配置
# ============================================================================

REQUEST_CONFIG: Dict[str, any] = {
    "timeout": 10,  # 请求超时时间 (秒)
    "max_retries": 3,  # 最大重试次数
    "verify_ssl": False,  # 是否验证SSL证书
    "connect_timeout": 5,  # 连接超时
    "read_timeout": 10,  # 读取超时
}
"""HTTP 请求配置"""


# ============================================================================
# 缓存配置
# ============================================================================

CACHE_CONFIG: Dict[str, any] = {
    "cache_dir": "./cache/searxng",  # 缓存目录
    "ttl": 3600,  # 缓存有效期 (秒) - 1小时
    "max_size": 100,  # 最大缓存条目数
    "cleanup_interval": 300,  # 清理间隔 (秒) - 5分钟
}
"""缓存配置"""


# ============================================================================
# 日志配置
# ============================================================================

LOGGING_CONFIG: Dict[str, any] = {
    "level": os.getenv("SEARXNG_LOG_LEVEL", "INFO"),
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "date_format": "%Y-%m-%d %H:%M:%S",
}
"""日志配置"""


# ============================================================================
# 验证函数
# ============================================================================

def validate_category(category: str) -> bool:
    """
    验证搜索分类有效性
    
    参数:
        category: 搜索分类
    
    返回:
        bool: 分类是否有效
    """
    return category in CATEGORIES


def validate_language(language: str) -> bool:
    """
    验证语言代码有效性
    
    参数:
        language: 语言代码
    
    返回:
        bool: 语言代码是否有效
    """
    return language in LANGUAGES


def validate_time_range(time_range: str) -> bool:
    """
    验证时间范围有效性
    
    参数:
        time_range: 时间范围
    
    返回:
        bool: 时间范围是否有效
    """
    return time_range in TIME_RANGES


def validate_pageno(pageno: int) -> bool:
    """
    验证页码有效性
    
    参数:
        pageno: 页码
    
    返回:
        bool: 页码是否有效 (必须 >= 1)
    """
    return isinstance(pageno, int) and pageno >= 1


def validate_safesearch(safesearch: int) -> bool:
    """
    验证安全搜索参数有效性
    
    参数:
        safesearch: 安全搜索 (0/1/2)
    
    返回:
        bool: 安全搜索参数是否有效
    """
    return safesearch in (0, 1, 2)


# ============================================================================
# 获取配置函数
# ============================================================================

def get_config() -> Dict[str, any]:
    """
    获取完整配置字典
    
    返回:
        包含所有配置的字典
    """
    return {
        "base_url": SEARXNG_BASE_URL,
        "categories": CATEGORIES,
        "languages": LANGUAGES,
        "time_ranges": TIME_RANGES,
        "default_params": DEFAULT_PARAMS,
        "request_config": REQUEST_CONFIG,
        "cache_config": CACHE_CONFIG,
        "logging_config": LOGGING_CONFIG,
    }


def get_supported_categories() -> List[str]:
    """获取所有支持的分类"""
    return list(CATEGORIES.keys())


def get_supported_languages() -> List[str]:
    """获取所有支持的语言"""
    return list(LANGUAGES.keys())


def get_supported_time_ranges() -> List[str]:
    """获取所有支持的时间范围"""
    return list(TIME_RANGES.keys())
