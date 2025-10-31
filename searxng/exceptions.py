"""
Searxng 模块异常定义

定义所有 Searxng 模块使用的异常类。
"""


# ============================================================================
# 基础异常
# ============================================================================

class SearchxngException(Exception):
    """
    Searxng 模块基础异常
    
    所有 Searxng 相关异常都继承自此异常。
    """
    pass


# ============================================================================
# 网络相关异常
# ============================================================================

class ConnectionError(SearchxngException):
    """
    连接错误异常
    
    当无法连接到 Searxng 服务时抛出。
    
    可重试: 是 (最多3次)
    建议延迟: 1s, 2s, 4s
    """
    
    def __init__(self, message: str = "无法连接到 Searxng 服务"):
        super().__init__(message)
        self.message = message
        self.retryable = True
        self.retry_delays = [1, 2, 4]


class TimeoutError(SearchxngException):
    """
    超时错误异常
    
    当请求超过设定的超时时间时抛出。
    
    可重试: 是 (最多2次)
    建议延迟: 2s, 4s
    """
    
    def __init__(self, message: str = "Searxng 请求超时"):
        super().__init__(message)
        self.message = message
        self.retryable = True
        self.retry_delays = [2, 4]


class ServiceUnavailableError(SearchxngException):
    """
    服务不可用异常
    
    当 Searxng 服务返回 5xx 错误时抛出。
    
    可重试: 是 (最多3次)
    建议延迟: 1s, 2s, 4s
    """
    
    def __init__(self, message: str = "Searxng 服务暂时不可用", status_code: int = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.retryable = True
        self.retry_delays = [1, 2, 4]


# ============================================================================
# 参数相关异常
# ============================================================================

class InvalidParameterError(SearchxngException):
    """
    参数无效异常
    
    当传入的参数无效时抛出。
    
    可重试: 否
    原因: 参数本身有问题，重试不会解决
    """
    
    def __init__(self, message: str = "提供的参数无效"):
        super().__init__(message)
        self.message = message
        self.retryable = False


class InvalidCategoryError(InvalidParameterError):
    """分类参数无效"""
    
    def __init__(self, category: str):
        super().__init__(f"无效的搜索分类: {category}")
        self.category = category


class InvalidLanguageError(InvalidParameterError):
    """语言参数无效"""
    
    def __init__(self, language: str):
        super().__init__(f"无效的语言代码: {language}")
        self.language = language


class InvalidTimeRangeError(InvalidParameterError):
    """时间范围参数无效"""
    
    def __init__(self, time_range: str):
        super().__init__(f"无效的时间范围: {time_range}")
        self.time_range = time_range


# ============================================================================
# 解析相关异常
# ============================================================================

class ParseError(SearchxngException):
    """
    解析错误异常
    
    当无法解析 Searxng 返回的响应时抛出。
    
    可重试: 否
    原因: 响应格式可能已更改或数据损坏
    """
    
    def __init__(self, message: str = "无法解析 Searxng 响应"):
        super().__init__(message)
        self.message = message
        self.retryable = False


class InvalidResponseFormatError(ParseError):
    """响应格式无效"""
    
    def __init__(self, expected_format: str = "json"):
        super().__init__(f"无效的响应格式，期望: {expected_format}")


# ============================================================================
# 缓存相关异常
# ============================================================================

class CacheError(SearchxngException):
    """
    缓存错误异常
    
    当缓存操作失败时抛出。
    """
    
    def __init__(self, message: str = "缓存操作失败"):
        super().__init__(message)
        self.message = message


class CacheReadError(CacheError):
    """缓存读取失败"""
    
    def __init__(self, key: str, reason: str = "未知原因"):
        super().__init__(f"无法读取缓存 {key}: {reason}")
        self.key = key
        self.reason = reason


class CacheWriteError(CacheError):
    """缓存写入失败"""
    
    def __init__(self, key: str, reason: str = "未知原因"):
        super().__init__(f"无法写入缓存 {key}: {reason}")
        self.key = key
        self.reason = reason


# ============================================================================
# HTTP 相关异常
# ============================================================================

class HTTPError(SearchxngException):
    """
    HTTP 错误异常
    
    当 HTTP 请求返回错误状态码时抛出。
    """
    
    def __init__(self, status_code: int, message: str = None):
        msg = message or f"HTTP 错误: {status_code}"
        super().__init__(msg)
        self.status_code = status_code
        self.message = msg
        
        # 判断是否可重试
        self.retryable = status_code >= 500  # 5xx 错误可重试
        if status_code == 429:  # Rate limiting
            self.retryable = True
        
        self.retry_delays = [1, 2, 4] if self.retryable else []


class BadRequestError(HTTPError):
    """400 错误"""
    
    def __init__(self, message: str = "请求格式错误"):
        super().__init__(400, message)


class NotFoundError(HTTPError):
    """404 错误"""
    
    def __init__(self, message: str = "资源不存在"):
        super().__init__(404, message)


class RateLimitError(HTTPError):
    """429 错误 - 请求过频繁"""
    
    def __init__(self, message: str = "请求过频繁"):
        super().__init__(429, message)
        self.retryable = True
        self.retry_delays = [5, 10, 20]


class InternalServerError(HTTPError):
    """500 错误"""
    
    def __init__(self, message: str = "服务器内部错误"):
        super().__init__(500, message)


# ============================================================================
# 异常处理辅助函数
# ============================================================================

def should_retry(exception: Exception) -> bool:
    """
    判断异常是否应该重试
    
    参数:
        exception: 异常实例
    
    返回:
        bool: 是否应该重试
    """
    if hasattr(exception, 'retryable'):
        return exception.retryable
    return False


def get_retry_delays(exception: Exception) -> list:
    """
    获取异常的推荐重试延迟列表
    
    参数:
        exception: 异常实例
    
    返回:
        list: 重试延迟列表 (秒)
    """
    if hasattr(exception, 'retry_delays'):
        return exception.retry_delays
    return []


def is_retriable_error(exception: Exception) -> bool:
    """
    简洁的判断异常是否可重试的方法
    
    参数:
        exception: 异常实例
    
    返回:
        bool: 是否可重试
    """
    return should_retry(exception)
