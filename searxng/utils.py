"""
Searxng 模块工具函数

提供 URL 编码、参数验证、数据清理等实用函数。
"""

import hashlib
import json
import logging
import time
import urllib.parse
from datetime import datetime, timedelta
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, Tuple

from .exceptions import InvalidParameterError


logger = logging.getLogger(__name__)


# ============================================================================
# URL 相关函数
# ============================================================================

def encode_query(query: str) -> str:
    """
    对搜索查询进行 URL 编码
    
    参数:
        query: 原始查询字符串
    
    返回:
        URL 编码后的查询字符串
    """
    if not query:
        raise InvalidParameterError("查询不能为空")
    
    return urllib.parse.quote(query)


def decode_query(encoded_query: str) -> str:
    """
    解码 URL 编码的查询字符串
    
    参数:
        encoded_query: URL 编码的查询字符串
    
    返回:
        解码后的查询字符串
    """
    return urllib.parse.unquote(encoded_query)


def build_query_string(params: Dict[str, Any]) -> str:
    """
    从参数字典构建查询字符串
    
    参数:
        params: 参数字典
    
    返回:
        查询字符串 (不包含 ?)
    """
    if not params:
        return ""
    
    # 过滤 None 和空字符串值
    filtered_params = {
        k: v for k, v in params.items()
        if v is not None and v != ""
    }
    
    return urllib.parse.urlencode(filtered_params)


def parse_query_string(query_string: str) -> Dict[str, Any]:
    """
    解析查询字符串到参数字典
    
    参数:
        query_string: 查询字符串
    
    返回:
        参数字典
    """
    if not query_string:
        return {}
    
    return dict(urllib.parse.parse_qsl(query_string))


# ============================================================================
# 参数验证和清理
# ============================================================================

def validate_and_clean_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    验证并清理参数字典
    
    参数:
        params: 原始参数字典
    
    返回:
        清理后的参数字典
    
    异常:
        InvalidParameterError: 参数无效
    """
    cleaned = {}
    
    for key, value in params.items():
        # 移除 None 和空字符串
        if value is None or value == "":
            continue
        
        # 验证关键参数
        if key == "query" and not isinstance(value, str):
            raise InvalidParameterError(f"查询必须是字符串，得到: {type(value)}")
        
        if key == "pageno":
            if not isinstance(value, int) or value < 1:
                raise InvalidParameterError(f"页码必须是正整数，得到: {value}")
        
        if key == "safesearch":
            if value not in (0, 1, 2):
                raise InvalidParameterError(f"安全搜索必须是 0/1/2，得到: {value}")
        
        cleaned[key] = value
    
    return cleaned


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """
    清理文本数据
    
    - 移除多余空格
    - 处理特殊字符
    - 可选的长度限制
    
    参数:
        text: 原始文本
        max_length: 最大长度 (可选)
    
    返回:
        清理后的文本
    """
    if not isinstance(text, str):
        return ""
    
    # 移除多余空格
    text = " ".join(text.split())
    
    # 限制长度
    if max_length and len(text) > max_length:
        text = text[:max_length] + "..."
    
    return text


def clean_url(url: str) -> str:
    """
    清理 URL
    
    参数:
        url: 原始 URL
    
    返回:
        清理后的 URL
    """
    if not isinstance(url, str):
        return ""
    
    # 移除多余空格
    url = url.strip()
    
    # 确保有协议
    if url and not url.startswith(("http://", "https://", "ftp://")):
        url = "https://" + url
    
    return url


# ============================================================================
# 哈希和键生成
# ============================================================================

def generate_cache_key(query: str, category: str = "", language: str = "") -> str:
    """
    生成缓存键
    
    参数:
        query: 搜索查询
        category: 搜索分类
        language: 语言
    
    返回:
        缓存键
    """
    key_parts = [query, category, language]
    key_string = "|".join(str(p) for p in key_parts if p)
    
    # 使用 MD5 哈希生成短的、统一的键
    return hashlib.md5(key_string.encode()).hexdigest()


def generate_request_id() -> str:
    """
    生成唯一的请求 ID
    
    返回:
        请求 ID
    """
    timestamp = str(time.time() * 1000).split(".")[0]
    random_part = hashlib.md5(str(time.time()).encode()).hexdigest()[:8]
    return f"{timestamp}_{random_part}"


# ============================================================================
# 日期处理
# ============================================================================

def parse_datetime(date_string: str) -> Optional[datetime]:
    """
    解析日期字符串
    
    支持多种日期格式:
    - ISO 8601: 2024-01-15T10:30:00Z
    - RFC 2822: Mon, 15 Jan 2024 10:30:00 +0000
    - 相对时间: 1 hour ago, 2 days ago
    
    参数:
        date_string: 日期字符串
    
    返回:
        datetime 对象，或 None 如果无法解析
    """
    if not date_string:
        return None
    
    try:
        # 尝试 ISO 8601 格式
        if "T" in date_string:
            # 移除时区信息再解析
            if "Z" in date_string:
                date_string = date_string.replace("Z", "+00:00")
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        
        # 尝试标准格式
        for fmt in [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%d/%m/%Y",
            "%m/%d/%Y",
        ]:
            try:
                return datetime.strptime(date_string.strip(), fmt)
            except ValueError:
                continue
        
        # 尝试相对时间
        return parse_relative_time(date_string)
    
    except Exception as e:
        logger.warning(f"无法解析日期字符串 '{date_string}': {e}")
        return None


def parse_relative_time(relative_string: str) -> Optional[datetime]:
    """
    解析相对时间字符串
    
    示例: "1 hour ago", "2 days ago", "yesterday"
    
    参数:
        relative_string: 相对时间字符串
    
    返回:
        datetime 对象，或 None 如果无法解析
    """
    relative_string = relative_string.lower().strip()
    
    # 处理特殊情况
    if relative_string == "today":
        return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    elif relative_string == "yesterday":
        return (datetime.now() - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    # 解析 "X unit ago" 格式
    parts = relative_string.split()
    if len(parts) >= 3 and parts[-1] == "ago":
        try:
            amount = int(parts[0])
            unit = parts[1].rstrip("s")  # 移除复数 s
            
            now = datetime.now()
            
            if unit == "hour":
                return now - timedelta(hours=amount)
            elif unit == "day":
                return now - timedelta(days=amount)
            elif unit == "week":
                return now - timedelta(weeks=amount)
            elif unit == "month":
                return now - timedelta(days=amount * 30)
            elif unit == "year":
                return now - timedelta(days=amount * 365)
        except (ValueError, IndexError):
            pass
    
    return None


def format_datetime(dt: datetime, format_string: str = "%Y-%m-%dT%H:%M:%SZ") -> str:
    """
    格式化 datetime 对象
    
    参数:
        dt: datetime 对象
        format_string: 格式字符串
    
    返回:
        格式化的日期字符串
    """
    if not isinstance(dt, datetime):
        return ""
    
    return dt.strftime(format_string)


# ============================================================================
# 数据处理
# ============================================================================

def deduplicate_list(items: List[Dict], key: str = "url") -> List[Dict]:
    """
    移除列表中的重复项
    
    参数:
        items: 项目列表
        key: 用于判断重复的键
    
    返回:
        去重后的列表
    """
    seen = set()
    deduplicated = []
    
    for item in items:
        if isinstance(item, dict) and key in item:
            value = item[key]
            if value not in seen:
                seen.add(value)
                deduplicated.append(item)
        else:
            deduplicated.append(item)
    
    return deduplicated


def filter_by_date_range(
    items: List[Dict],
    date_key: str = "publish_date",
    days_ago: int = 7
) -> List[Dict]:
    """
    按日期范围过滤项目
    
    参数:
        items: 项目列表
        date_key: 日期字段键
        days_ago: 向后看天数
    
    返回:
        过滤后的列表
    """
    cutoff_date = datetime.now() - timedelta(days=days_ago)
    filtered = []
    
    for item in items:
        if isinstance(item, dict) and date_key in item:
            try:
                item_date = parse_datetime(item[date_key])
                if item_date and item_date > cutoff_date:
                    filtered.append(item)
            except Exception:
                # 日期解析失败时保留项目
                filtered.append(item)
        else:
            filtered.append(item)
    
    return filtered


def json_serialize(obj: Any) -> str:
    """
    将对象序列化为 JSON 字符串
    
    参数:
        obj: 要序列化的对象
    
    返回:
        JSON 字符串
    """
    return json.dumps(obj, ensure_ascii=False, indent=2)


def json_deserialize(json_string: str) -> Any:
    """
    从 JSON 字符串反序列化对象
    
    参数:
        json_string: JSON 字符串
    
    返回:
        反序列化的对象
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        logger.error(f"JSON 反序列化失败: {e}")
        return None


# ============================================================================
# 装饰器
# ============================================================================

def retry_on_exception(
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Tuple[type, ...] = (Exception,)
) -> Callable:
    """
    重试装饰器
    
    参数:
        max_retries: 最大重试次数
        delay: 初始延迟 (秒)
        backoff: 延迟倍数
        exceptions: 要捕获的异常类型
    
    返回:
        装饰器函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"{func.__name__} 第 {attempt + 1} 次尝试失败，"
                            f"将在 {current_delay}s 后重试: {e}"
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"{func.__name__} 在 {max_retries} 次尝试后仍失败"
                        )
            
            raise last_exception
        
        return wrapper
    
    return decorator


def timeout_handler(timeout_seconds: int) -> Callable:
    """
    超时处理装饰器
    
    参数:
        timeout_seconds: 超时时间 (秒)
    
    返回:
        装饰器函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            import signal
            
            def timeout_handler_signal(signum, frame):
                raise TimeoutError(f"{func.__name__} 执行超时（{timeout_seconds}s）")
            
            # 设置信号处理器
            old_handler = signal.signal(signal.SIGALRM, timeout_handler_signal)
            signal.alarm(timeout_seconds)
            
            try:
                result = func(*args, **kwargs)
            finally:
                # 恢复信号处理器
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)
            
            return result
        
        return wrapper
    
    return decorator
