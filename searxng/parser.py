"""
Searxng 模块数据结构和结果解析器

定义数据类和解析逻辑。
"""

import logging
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

from .exceptions import ParseError, InvalidResponseFormatError
from .utils import (
    sanitize_text, clean_url, parse_datetime, 
    format_datetime, deduplicate_list
)


logger = logging.getLogger(__name__)


# ============================================================================
# 数据结构
# ============================================================================

@dataclass
class SearchResult:
    """
    单个搜索结果
    
    属性:
        title: 结果标题
        url: 结果 URL
        content: 结果摘要/内容
        engine: 搜索引擎/数据源
        publish_date: 发布日期
        image_url: 缩略图/图片 URL
        metadata: 额外元数据
    """
    title: str
    url: str
    content: str
    engine: str
    publish_date: Optional[str] = None
    image_url: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """数据验证和清理"""
        self.title = sanitize_text(self.title, max_length=500)
        self.url = clean_url(self.url)
        self.content = sanitize_text(self.content, max_length=1000)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        import json
        return json.dumps(self.to_dict(), ensure_ascii=False)


@dataclass
class SearchResponse:
    """
    完整搜索响应
    
    属性:
        query: 搜索查询
        total_results: 结果总数
        results: 结果列表
        execution_time: 执行时间 (秒)
        engines_used: 使用的搜索引擎列表
        answer: 直接答案 (如果有)
    """
    query: str
    total_results: int
    results: List[SearchResult]
    execution_time: float
    engines_used: List[str] = field(default_factory=list)
    answer: Optional[str] = None
    
    def __post_init__(self):
        """后处理"""
        if not self.engines_used:
            self.engines_used = []
        if not self.results:
            self.results = []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "query": self.query,
            "total_results": self.total_results,
            "results": [r.to_dict() for r in self.results],
            "execution_time": self.execution_time,
            "engines_used": self.engines_used,
            "answer": self.answer,
        }
    
    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        import json
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
    
    @property
    def result_count(self) -> int:
        """返回的结果数量"""
        return len(self.results)


@dataclass
class CacheEntry:
    """
    缓存条目
    
    属性:
        key: 缓存键
        value: 缓存值 (SearchResponse)
        created_at: 创建时间戳
        ttl: 有效期 (秒)
    """
    key: str
    value: SearchResponse
    created_at: float
    ttl: int = 3600  # 默认1小时
    
    def is_expired(self) -> bool:
        """检查是否已过期"""
        import time
        return (time.time() - self.created_at) > self.ttl


# ============================================================================
# 结果解析器
# ============================================================================

class ResultParser:
    """搜索结果解析器"""
    
    @staticmethod
    def parse_response(raw_response: Dict[str, Any]) -> SearchResponse:
        """
        解析原始响应
        
        参数:
            raw_response: Searxng API 返回的原始 JSON
        
        返回:
            标准化的 SearchResponse 对象
        
        异常:
            InvalidResponseFormatError: 响应格式无效
            ParseError: 解析失败
        """
        try:
            if not isinstance(raw_response, dict):
                raise InvalidResponseFormatError("json")
            
            # 提取关键字段
            query = raw_response.get("query", "")
            results = raw_response.get("results", [])
            execution_time = raw_response.get("execution_time", 0.0)
            
            # 计数结果
            total_results = raw_response.get("number_of_results", len(results))
            
            # 获取搜索引擎列表
            engines_used = []
            if "engines" in raw_response:
                engines_used = list(raw_response.get("engines", {}).keys())
            
            # 获取直接答案
            answer = None
            if raw_response.get("answers"):
                answer = raw_response["answers"][0] if raw_response["answers"] else None
            
            # 解析结果
            parsed_results = ResultParser.extract_results(results)
            
            # 去重
            parsed_results = deduplicate_list(parsed_results, key="url")
            
            # 构建响应对象
            return SearchResponse(
                query=query,
                total_results=total_results,
                results=parsed_results,
                execution_time=execution_time,
                engines_used=engines_used,
                answer=answer,
            )
        
        except Exception as e:
            if isinstance(e, InvalidResponseFormatError):
                raise
            logger.error(f"解析响应失败: {e}")
            raise ParseError(f"无法解析 Searxng 响应: {str(e)}")
    
    @staticmethod
    def extract_results(results: List[Dict]) -> List[SearchResult]:
        """
        提取单个结果
        
        参数:
            results: 原始结果列表
        
        返回:
            标准化的 SearchResult 对象列表
        """
        parsed = []
        
        for result in results:
            try:
                parsed_result = ResultParser._parse_single_result(result)
                if parsed_result:
                    parsed.append(parsed_result)
            except Exception as e:
                logger.warning(f"跳过无效的结果: {e}")
                continue
        
        return parsed
    
    @staticmethod
    def _parse_single_result(result: Dict[str, Any]) -> Optional[SearchResult]:
        """
        解析单个结果项
        
        参数:
            result: 单个结果字典
        
        返回:
            SearchResult 对象，或 None 如果验证失败
        """
        # 验证必要字段
        if not isinstance(result, dict):
            return None
        
        title = result.get("title", "")
        url = result.get("url", "")
        
        if not title or not url:
            return None
        
        # 提取字段
        content = result.get("content", "")
        engine = result.get("engine", "unknown")
        publish_date = result.get("publish_date")
        image_url = result.get("image")
        
        # 标准化日期
        if publish_date:
            publish_date = ResultParser.normalize_date(publish_date)
        
        # 收集元数据
        metadata = {}
        for key in ["score", "category", "type", "engines"]:
            if key in result:
                metadata[key] = result[key]
        
        return SearchResult(
            title=title,
            url=url,
            content=content,
            engine=engine,
            publish_date=publish_date,
            image_url=image_url,
            metadata=metadata,
        )
    
    @staticmethod
    def normalize_date(date_str: str) -> Optional[str]:
        """
        标准化日期格式
        
        参数:
            date_str: 原始日期字符串
        
        返回:
            ISO 8601 格式的日期字符串，或 None
        """
        if not date_str:
            return None
        
        try:
            dt = parse_datetime(date_str)
            if dt:
                return format_datetime(dt)
            return None
        except Exception as e:
            logger.warning(f"无法标准化日期 '{date_str}': {e}")
            return None
    
    @staticmethod
    def deduplicate(results: List[SearchResult]) -> List[SearchResult]:
        """
        去重结果
        
        参数:
            results: 原始结果列表
        
        返回:
            去重后的结果列表
        """
        seen_urls = set()
        deduplicated = []
        
        for result in results:
            if result.url not in seen_urls:
                seen_urls.add(result.url)
                deduplicated.append(result)
            else:
                logger.debug(f"去重: 移除重复 URL {result.url}")
        
        return deduplicated
    
    @staticmethod
    def filter_by_engine(
        results: List[SearchResult],
        engine: str
    ) -> List[SearchResult]:
        """
        按搜索引擎过滤结果
        
        参数:
            results: 结果列表
            engine: 搜索引擎名称
        
        返回:
            过滤后的结果列表
        """
        return [r for r in results if r.engine == engine]
    
    @staticmethod
    def sort_by_date(
        results: List[SearchResult],
        descending: bool = True
    ) -> List[SearchResult]:
        """
        按日期排序结果
        
        参数:
            results: 结果列表
            descending: 是否降序 (最新优先)
        
        返回:
            排序后的结果列表
        """
        def get_date(result: SearchResult) -> float:
            if result.publish_date:
                try:
                    dt = parse_datetime(result.publish_date)
                    if dt:
                        return dt.timestamp()
                except Exception:
                    pass
            return 0
        
        return sorted(results, key=get_date, reverse=descending)
    
    @staticmethod
    def limit_results(
        results: List[SearchResult],
        limit: int
    ) -> List[SearchResult]:
        """
        限制结果数量
        
        参数:
            results: 结果列表
            limit: 最大数量
        
        返回:
            限制后的结果列表
        """
        return results[:limit]
