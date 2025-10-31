"""
Searxng 模块缓存管理器

管理搜索结果缓存。
"""

import hashlib
import json
import logging
import os
import time
from pathlib import Path
from typing import Dict, Optional

from .exceptions import CacheError, CacheReadError, CacheWriteError
from .parser import SearchResponse, CacheEntry
from .utils import generate_cache_key


logger = logging.getLogger(__name__)


# ============================================================================
# 缓存管理器
# ============================================================================

class CacheManager:
    """
    搜索结果缓存管理器
    
    属性:
        cache_dir: 缓存目录
        ttl: 缓存有效期 (秒)
        max_size: 最大缓存条目数
    """
    
    def __init__(
        self,
        cache_dir: str = "./cache/searxng",
        ttl: int = 3600,
        max_size: int = 100,
    ):
        """
        初始化缓存管理器
        
        参数:
            cache_dir: 缓存目录
            ttl: 缓存有效期 (秒)
            max_size: 最大缓存条目数
        """
        self.cache_dir = Path(cache_dir)
        self.ttl = ttl
        self.max_size = max_size
        
        # 创建缓存目录
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # 内存索引 (快速查询)
        self._index: Dict[str, float] = {}  # key -> timestamp
        
        # 加载索引
        self._load_index()
        
        logger.info(f"初始化 CacheManager: {self.cache_dir} (TTL={ttl}s, MaxSize={max_size})")
    
    def get(self, key: str) -> Optional[SearchResponse]:
        """
        获取缓存
        
        参数:
            key: 缓存键
        
        返回:
            SearchResponse 对象，或 None 如果不存在或已过期
        """
        try:
            # 检查索引中是否存在
            if key not in self._index:
                logger.debug(f"缓存缺失: {key}")
                return None
            
            # 检查是否过期
            if not self._is_valid(key):
                logger.debug(f"缓存已过期: {key}")
                self._delete_file(key)
                del self._index[key]
                return None
            
            # 读取文件
            cache_file = self._get_cache_file(key)
            if not cache_file.exists():
                logger.warning(f"缓存文件不存在: {cache_file}")
                del self._index[key]
                return None
            
            with open(cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # 反序列化
            response = self._deserialize(data)
            
            logger.debug(f"缓存命中: {key}")
            return response
        
        except Exception as e:
            logger.error(f"读取缓存失败 {key}: {e}")
            raise CacheReadError(key, str(e))
    
    def set(self, key: str, value: SearchResponse) -> None:
        """
        设置缓存
        
        参数:
            key: 缓存键
            value: SearchResponse 对象
        
        异常:
            CacheWriteError: 写入失败
        """
        try:
            # 检查大小限制
            if len(self._index) >= self.max_size:
                self._cleanup_lru()
            
            # 序列化
            data = self._serialize(value)
            
            # 写入文件
            cache_file = self._get_cache_file(key)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # 更新索引
            self._index[key] = time.time()
            
            logger.debug(f"缓存写入: {key}")
        
        except Exception as e:
            logger.error(f"写入缓存失败 {key}: {e}")
            raise CacheWriteError(key, str(e))
    
    def delete(self, key: str) -> None:
        """
        删除缓存
        
        参数:
            key: 缓存键
        """
        try:
            self._delete_file(key)
            if key in self._index:
                del self._index[key]
            logger.debug(f"缓存已删除: {key}")
        except Exception as e:
            logger.error(f"删除缓存失败 {key}: {e}")
    
    def clear(self) -> None:
        """清空所有缓存"""
        try:
            # 删除所有缓存文件
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
            
            # 清空索引
            self._index.clear()
            
            logger.info("缓存已清空")
        except Exception as e:
            logger.error(f"清空缓存失败: {e}")
    
    def is_valid(self, key: str) -> bool:
        """
        检查缓存是否有效
        
        参数:
            key: 缓存键
        
        返回:
            bool: 缓存是否有效
        """
        if key not in self._index:
            return False
        
        return self._is_valid(key)
    
    def get_status(self) -> Dict:
        """
        获取缓存状态
        
        返回:
            状态信息字典
        """
        return {
            "cache_dir": str(self.cache_dir),
            "ttl": self.ttl,
            "max_size": self.max_size,
            "current_size": len(self._index),
            "cache_files": len(list(self.cache_dir.glob("*.json"))),
        }
    
    # ========================================================================
    # 私有方法
    # ========================================================================
    
    def _get_cache_file(self, key: str) -> Path:
        """获取缓存文件路径"""
        return self.cache_dir / f"{key}.json"
    
    def _delete_file(self, key: str) -> None:
        """删除缓存文件"""
        cache_file = self._get_cache_file(key)
        if cache_file.exists():
            cache_file.unlink()
    
    def _is_valid(self, key: str) -> bool:
        """检查缓存是否过期"""
        if key not in self._index:
            return False
        
        timestamp = self._index[key]
        age = time.time() - timestamp
        return age < self.ttl
    
    def _cleanup_lru(self) -> None:
        """使用 LRU 策略清理缓存"""
        if not self._index:
            return
        
        # 找到最旧的条目
        oldest_key = min(self._index.keys(), key=lambda k: self._index[k])
        
        self.delete(oldest_key)
        logger.debug(f"LRU 清理: 删除 {oldest_key}")
    
    def _load_index(self) -> None:
        """加载缓存索引"""
        self._index.clear()
        
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                # 从文件名提取时间戳
                stat = cache_file.stat()
                key = cache_file.stem  # 移除 .json 后缀
                self._index[key] = stat.st_mtime
            except Exception as e:
                logger.warning(f"加载索引失败 {cache_file}: {e}")
    
    def _serialize(self, response: SearchResponse) -> Dict:
        """序列化 SearchResponse"""
        return {
            "query": response.query,
            "total_results": response.total_results,
            "results": [r.to_dict() for r in response.results],
            "execution_time": response.execution_time,
            "engines_used": response.engines_used,
            "answer": response.answer,
            "cached_at": time.time(),
        }
    
    def _deserialize(self, data: Dict) -> SearchResponse:
        """反序列化为 SearchResponse"""
        from .parser import SearchResult
        
        results = [
            SearchResult(**result) for result in data.get("results", [])
        ]
        
        return SearchResponse(
            query=data["query"],
            total_results=data["total_results"],
            results=results,
            execution_time=data["execution_time"],
            engines_used=data.get("engines_used", []),
            answer=data.get("answer"),
        )
    
    @staticmethod
    def generate_key(
        query: str,
        category: str = "",
        language: str = ""
    ) -> str:
        """
        生成缓存键
        
        参数:
            query: 搜索查询
            category: 搜索分类
            language: 语言
        
        返回:
            缓存键
        """
        return generate_cache_key(query, category, language)
