"""
Searxng 模块搜索客户端

实现与 Searxng 服务的通信。
"""

import logging
import time
from typing import Any, Dict, Optional, List

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from . import config
from .exceptions import (
    ConnectionError, TimeoutError, ServiceUnavailableError,
    InvalidParameterError, InvalidCategoryError, InvalidLanguageError,
    InvalidTimeRangeError, HTTPError, should_retry, get_retry_delays
)
from .parser import SearchResponse
from .utils import (
    encode_query, build_query_string, validate_and_clean_params,
    generate_request_id, retry_on_exception
)


logger = logging.getLogger(__name__)


# ============================================================================
# 搜索客户端
# ============================================================================

class SearchClient:
    """
    Searxng 搜索客户端
    
    提供与 Searxng 服务通信的接口。
    
    属性:
        base_url: Searxng 服务地址
        timeout: 请求超时时间 (秒)
        max_retries: 最大重试次数
        verify_ssl: 是否验证 SSL 证书
        session: requests.Session 实例
    """
    
    def __init__(
        self,
        base_url: str = None,
        timeout: int = None,
        max_retries: int = None,
        verify_ssl: bool = None,
    ):
        """
        初始化搜索客户端
        
        参数:
            base_url: Searxng 服务地址 (默认从配置读取)
            timeout: 请求超时时间 (默认从配置读取)
            max_retries: 最大重试次数 (默认从配置读取)
            verify_ssl: 是否验证 SSL 证书 (默认从配置读取)
        """
        # 使用提供的参数或从配置读取默认值
        self.base_url = base_url or config.SEARXNG_BASE_URL
        self.timeout = timeout or config.REQUEST_CONFIG["timeout"]
        self.max_retries = max_retries or config.REQUEST_CONFIG["max_retries"]
        self.verify_ssl = verify_ssl if verify_ssl is not None else config.REQUEST_CONFIG["verify_ssl"]
        
        # 初始化 session
        self.session = self._create_session()
        
        logger.info(f"初始化 SearchClient: {self.base_url}")
    
    def _create_session(self) -> requests.Session:
        """
        创建配置好的 requests.Session
        
        返回:
            配置后的 Session 实例
        """
        session = requests.Session()
        
        # 配置重试策略
        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
            raise_on_status=False,  # 不在重试时抛出异常
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # 设置默认超时
        session.timeout = self.timeout
        
        # 添加用户代理 (使用标准的浏览器 UA，避免被阻止)
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })
        
        return session
    
    def health_check(self) -> bool:
        """
        检查 Searxng 服务状态
        
        返回:
            bool: 服务是否正常
        """
        try:
            response = self.session.get(
                f"{self.base_url}/",
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"健康检查失败: {e}")
            return False
    
    def search(
        self,
        query: str,
        categories: str = "general",
        language: str = "all",
        time_range: str = "",
        pageno: int = 1,
        safesearch: int = 0,
        format: str = "json",
    ) -> SearchResponse:
        """
        执行搜索
        
        参数:
            query: 搜索关键词
            categories: 搜索分类 (general/news/images/videos)
            language: 语言代码
            time_range: 时间范围 (day/week/month/year)
            pageno: 页码 (1-based)
            safesearch: 安全搜索 (0=off, 1=moderate, 2=strict)
            format: 返回格式 (json/xml)
        
        返回:
            SearchResponse 对象
        
        异常:
            InvalidParameterError: 参数无效
            ConnectionError: 连接失败
            TimeoutError: 请求超时
            ServiceUnavailableError: 服务不可用
        """
        # 验证参数
        self._validate_parameters(
            query=query,
            categories=categories,
            language=language,
            time_range=time_range,
            pageno=pageno,
            safesearch=safesearch,
        )
        
        # 构建请求参数
        params = self._build_params(
            query=query,
            categories=categories,
            language=language,
            time_range=time_range,
            pageno=pageno,
            safesearch=safesearch,
            format=format,
        )
        
        # 执行请求
        return self._make_request(params)
    
    def search_news(
        self,
        query: str,
        language: str = "all",
        time_range: str = "week",
        pageno: int = 1,
    ) -> SearchResponse:
        """
        搜索新闻
        
        参数:
            query: 搜索关键词
            language: 语言代码
            time_range: 时间范围
            pageno: 页码
        
        返回:
            SearchResponse 对象
        """
        return self.search(
            query=query,
            categories="news",
            language=language,
            time_range=time_range,
            pageno=pageno,
        )
    
    def search_general(
        self,
        query: str,
        language: str = "all",
        pageno: int = 1,
    ) -> SearchResponse:
        """
        通用搜索
        
        参数:
            query: 搜索关键词
            language: 语言代码
            pageno: 页码
        
        返回:
            SearchResponse 对象
        """
        return self.search(
            query=query,
            categories="general",
            language=language,
            pageno=pageno,
        )
    
    def search_images(
        self,
        query: str,
        pageno: int = 1,
    ) -> SearchResponse:
        """
        图片搜索
        
        参数:
            query: 搜索关键词
            pageno: 页码
        
        返回:
            SearchResponse 对象
        """
        return self.search(
            query=query,
            categories="images",
            pageno=pageno,
        )
    
    def get_categories(self) -> List[str]:
        """获取支持的搜索分类列表"""
        return list(config.CATEGORIES.keys())
    
    def get_languages(self) -> List[str]:
        """获取支持的语言列表"""
        return list(config.LANGUAGES.keys())
    
    def get_time_ranges(self) -> List[str]:
        """获取支持的时间范围列表"""
        return list(config.TIME_RANGES.keys())
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取服务状态信息
        
        返回:
            状态信息字典
        """
        return {
            "base_url": self.base_url,
            "timeout": self.timeout,
            "max_retries": self.max_retries,
            "verify_ssl": self.verify_ssl,
            "healthy": self.health_check(),
            "timestamp": time.time(),
        }
    
    # ========================================================================
    # 私有方法
    # ========================================================================
    
    def _validate_parameters(self, **kwargs) -> None:
        """
        验证所有参数
        
        异常:
            InvalidParameterError: 参数无效
        """
        # 验证查询
        if not kwargs.get("query"):
            raise InvalidParameterError("搜索查询不能为空")
        
        # 验证分类
        if not config.validate_category(kwargs.get("categories")):
            raise InvalidCategoryError(kwargs.get("categories"))
        
        # 验证语言
        if not config.validate_language(kwargs.get("language")):
            raise InvalidLanguageError(kwargs.get("language"))
        
        # 验证时间范围
        if not config.validate_time_range(kwargs.get("time_range")):
            raise InvalidTimeRangeError(kwargs.get("time_range"))
        
        # 验证页码
        if not config.validate_pageno(kwargs.get("pageno")):
            raise InvalidParameterError(f"无效的页码: {kwargs.get('pageno')}")
        
        # 验证安全搜索
        if not config.validate_safesearch(kwargs.get("safesearch")):
            raise InvalidParameterError(f"无效的安全搜索值: {kwargs.get('safesearch')}")
    
    def _build_params(self, **kwargs) -> Dict[str, Any]:
        """构建请求参数"""
        params = {
            "q": encode_query(kwargs["query"]),
            "categories": kwargs["categories"],
            "language": kwargs["language"],
            "pageno": kwargs["pageno"],
            "safesearch": kwargs["safesearch"],
        }
        
        # 注意: 不包含 format 参数，让 Searxng 返回 HTML
        # 我们会解析 HTML 响应
        
        # 添加时间范围 (如果指定)
        if kwargs.get("time_range"):
            params["time_range"] = kwargs["time_range"]
        
        return params
    
    @retry_on_exception(
        max_retries=3,
        delay=1.0,
        backoff=2.0,
        exceptions=(ConnectionError, TimeoutError, ServiceUnavailableError)
    )
    def _make_request(self, params: Dict[str, Any]) -> str:
        """
        执行 HTTP 请求获取 HTML 响应
        
        参数:
            params: 请求参数字典
        
        返回:
            HTML 响应文本
        
        异常:
            HTTPError: HTTP 请求错误
            TimeoutError: 请求超时
            ConnectionError: 连接失败
        """
        try:
            url = f"{self.base_url}/search"
            query_string = build_query_string(params)
            
            logger.debug(f"发起搜索请求: {url}?{query_string[:100]}...")
            
            # 直接发起请求，不添加 format 参数（Searxng 返回 HTML）
            response = self.session.get(
                url,
                params=params,
                timeout=self.timeout,
                verify=self.verify_ssl,
            )
            
            # 检查状态码
            if response.status_code != 200:
                self._handle_http_error(response.status_code, response.text)
            
            logger.info(f"搜索成功: 获取 HTML 响应")
            return response.text
        
        except requests.exceptions.Timeout as e:
            logger.error(f"请求超时: {e}")
            raise TimeoutError(f"Searxng 请求超时 ({self.timeout}s)")
        
        except requests.exceptions.ConnectionError as e:
            logger.error(f"连接失败: {e}")
            raise ConnectionError(f"无法连接到 Searxng: {e}")
        
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常: {e}")
            raise HTTPError(0, str(e))
    
    def _handle_http_error(self, status_code: int, response_text: str = "") -> None:
        """
        处理 HTTP 错误
        
        参数:
            status_code: HTTP 状态码
            response_text: 响应文本
        
        异常:
            ServiceUnavailableError: 5xx 错误
            HTTPError: 其他错误
        """
        if 500 <= status_code < 600:
            raise ServiceUnavailableError(
                f"Searxng 服务错误 ({status_code})",
                status_code=status_code
            )
        else:
            raise HTTPError(status_code, response_text[:200])
    
    def __enter__(self):
        """支持 with 语句"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """支持 with 语句"""
        self.close()
    
    def close(self):
        """关闭连接"""
        if self.session:
            self.session.close()
            logger.debug("关闭 SearchClient 会话")
