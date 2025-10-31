# SenTrading - Searxng 数据获取模块设计文档

## 📋 文档版本

- **版本**: 1.0
- **更新日期**: 2024年
- **状态**: 设计阶段
- **优先级**: 高

---

## 🎯 需求概述

### 背景
SenTrading 项目需要集成 Searxng 作为新的新闻和通用信息数据源，用于获取实时市场动态、新闻、和其他相关信息。

### 目标
构建一个高效、可靠的 Searxng 数据获取模块，支持：
- 多关键词搜索
- 多分类搜索 (新闻、通用、图片等)
- 参数配置和定制
- 结果解析和数据提取
- 缓存管理
- 错误处理和重试

### 范围
- 实现 Searxng API 的 Python 包装器
- 支持 HTTP 请求构建和参数验证
- 实现搜索结果解析
- 集成到 SenTrading 框架中

---

## 📐 系统架构

### 三层架构设计

```
┌─────────────────────────────────────────┐
│     高层应用 (SenTrading Tools)         │
│  - get_news_by_searxng()               │
│  - get_global_news_by_searxng()        │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│   Searxng 适配层 (searxng_adapter.py)  │
│  - SearchClient                        │
│  - ResultParser                        │
│  - CacheManager                        │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│   HTTP 传输层 (HTTP Requests)          │
│  - requests.Session                    │
│  - 连接池管理                           │
│  - 超时和重试控制                       │
└─────────────────────────────────────────┘
```

### 主要组件

| 组件 | 文件 | 职责 |
|------|------|------|
| SearchClient | `searxng/client.py` | 处理HTTP请求、参数构建 |
| ResultParser | `searxng/parser.py` | 解析搜索结果、数据提取 |
| CacheManager | `searxng/cache.py` | 缓存管理、去重 |
| Configuration | `searxng/config.py` | 配置管理、常量定义 |
| Integration | `dataflows/searxng.py` | 与SenTrading框架集成 |

---

## 🔍 详细设计

### 1. 搜索客户端 (SearchClient)

#### 类定义
```python
class SearchClient:
    """
    Searxng 搜索客户端
    
    属性:
        base_url: Searxng 服务地址 (默认: http://localhost:8888)
        timeout: 请求超时时间 (秒)
        max_retries: 最大重试次数
        verify_ssl: 是否验证SSL证书
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:8888",
        timeout: int = 10,
        max_retries: int = 3,
        verify_ssl: bool = False
    ):
        pass
    
    def search(
        self,
        query: str,
        categories: str = "general",
        language: str = "all",
        time_range: str = "",
        pageno: int = 1,
        safesearch: int = 0,
        format: str = "json"
    ) -> Dict[str, Any]:
        """
        执行搜索请求
        
        参数:
            query: 搜索关键词
            categories: 搜索分类 (general/news/images/videos)
            language: 语言代码 (all/zh/en)
            time_range: 时间范围 (day/week/month/year)
            pageno: 页码 (1-based)
            safesearch: 安全搜索 (0=off, 1=moderate, 2=strict)
            format: 返回格式 (json/xml)
        
        返回:
            搜索结果字典
        
        异常:
            ConnectionError: 连接失败
            TimeoutError: 请求超时
            ValueError: 参数验证失败
        """
        pass
```

#### 主要方法

| 方法 | 描述 | 返回值 |
|------|------|--------|
| `search()` | 执行搜索 | `Dict[str, Any]` |
| `search_news()` | 专用新闻搜索 | `Dict[str, Any]` |
| `search_general()` | 通用搜索 | `Dict[str, Any]` |
| `get_categories()` | 获取支持的分类 | `List[str]` |
| `get_languages()` | 获取支持的语言 | `List[str]` |
| `health_check()` | 检查服务状态 | `bool` |

### 2. 结果解析器 (ResultParser)

#### 数据结构

```python
@dataclass
class SearchResult:
    """单个搜索结果"""
    title: str           # 标题
    url: str            # URL
    content: str        # 摘要/内容
    engine: str         # 数据源引擎
    publish_date: Optional[str]  # 发布日期
    image_url: Optional[str]     # 缩略图
    metadata: Dict[str, Any]     # 额外元数据

@dataclass
class SearchResponse:
    """完整搜索响应"""
    query: str              # 搜索词
    total_results: int      # 结果总数
    results: List[SearchResult]  # 结果列表
    execution_time: float   # 执行时间(秒)
    engines_used: List[str] # 使用的搜索引擎
```

#### 解析方法

```python
class ResultParser:
    """结果解析器"""
    
    @staticmethod
    def parse_response(raw_response: Dict[str, Any]) -> SearchResponse:
        """
        解析原始响应
        
        参数:
            raw_response: Searxng API 返回的原始JSON
        
        返回:
            标准化的 SearchResponse 对象
        """
        pass
    
    @staticmethod
    def extract_results(results: List[Dict]) -> List[SearchResult]:
        """
        提取单个结果
        
        参数:
            results: 原始结果列表
        
        返回:
            标准化的 SearchResult 对象列表
        """
        pass
    
    @staticmethod
    def normalize_date(date_str: str) -> Optional[str]:
        """
        标准化日期格式
        
        参数:
            date_str: 原始日期字符串
        
        返回:
            ISO 8601 格式的日期字符串
        """
        pass
    
    @staticmethod
    def deduplicate(results: List[SearchResult]) -> List[SearchResult]:
        """
        去重结果
        
        参数:
            results: 原始结果列表
        
        返回:
            去重后的结果列表
        """
        pass
```

### 3. 缓存管理器 (CacheManager)

```python
class CacheManager:
    """缓存管理器"""
    
    def __init__(
        self,
        cache_dir: str = "./cache/searxng",
        ttl: int = 3600,  # 缓存有效期(秒)
        max_size: int = 100  # 最大缓存条目数
    ):
        pass
    
    def get(self, key: str) -> Optional[SearchResponse]:
        """获取缓存"""
        pass
    
    def set(self, key: str, value: SearchResponse) -> None:
        """设置缓存"""
        pass
    
    def delete(self, key: str) -> None:
        """删除缓存"""
        pass
    
    def clear(self) -> None:
        """清空所有缓存"""
        pass
    
    def is_valid(self, key: str) -> bool:
        """检查缓存是否有效"""
        pass
    
    @staticmethod
    def generate_key(
        query: str,
        categories: str,
        language: str
    ) -> str:
        """生成缓存键"""
        pass
```

### 4. 配置管理 (Configuration)

```python
# searxng/config.py

# Searxng 服务配置
SEARXNG_BASE_URL = os.getenv(
    "SEARXNG_BASE_URL",
    "http://localhost:8888"
)

# 支持的分类
CATEGORIES = {
    "general": "通用搜索",
    "news": "新闻",
    "images": "图片",
    "videos": "视频",
    "social_media": "社交媒体",
    "it": "IT/科技",
    "science": "科学",
}

# 支持的语言
LANGUAGES = {
    "all": "所有语言",
    "zh": "中文",
    "en": "英文",
    "es": "西班牙语",
    "fr": "法语",
}

# 时间范围
TIME_RANGES = {
    "": "任何时间",
    "day": "过去24小时",
    "week": "过去7天",
    "month": "过去1个月",
    "year": "过去1年",
}

# 默认参数
DEFAULT_PARAMS = {
    "safesearch": 0,
    "format": "json",
    "pageno": 1,
}

# 请求配置
REQUEST_CONFIG = {
    "timeout": 10,
    "max_retries": 3,
    "verify_ssl": False,
}

# 缓存配置
CACHE_CONFIG = {
    "cache_dir": "./cache/searxng",
    "ttl": 3600,  # 1小时
    "max_size": 100,
}
```

### 5. 与 SenTrading 框架集成

#### 集成点
```python
# dataflows/searxng.py

def get_searxng_news(
    query: str,
    language: str = "zh",
    time_range: str = "week",
    pageno: int = 1
) -> pd.DataFrame:
    """
    通过 Searxng 获取新闻
    
    参数:
        query: 搜索关键词
        language: 语言代码
        time_range: 时间范围
        pageno: 页码
    
    返回:
        包含新闻的 DataFrame
        列: title, url, content, engine, publish_date, image_url
    """
    pass

def get_searxng_market_data(
    query: str,
    language: str = "en",
    pageno: int = 1
) -> pd.DataFrame:
    """
    通过 Searxng 获取市场数据
    
    参数:
        query: 搜索关键词
        language: 语言代码
        pageno: 页码
    
    返回:
        包含市场信息的 DataFrame
    """
    pass
```

---

## 📝 使用示例

### 基础使用

```python
from searxng.client import SearchClient

# 创建客户端
client = SearchClient(
    base_url="http://localhost:8888",
    timeout=10
)

# 执行搜索
result = client.search(
    query="Apple stock price",
    categories="news",
    language="en",
    time_range="week"
)

# 访问结果
for item in result.results:
    print(f"标题: {item.title}")
    print(f"链接: {item.url}")
    print(f"摘要: {item.content}")
    print(f"发布时间: {item.publish_date}")
    print("---")
```

### 带缓存的使用

```python
from searxng.client import SearchClient
from searxng.cache import CacheManager

# 创建客户端和缓存管理器
client = SearchClient()
cache = CacheManager(ttl=3600)

# 检查缓存
cache_key = CacheManager.generate_key("AAPL news", "news", "en")
cached_result = cache.get(cache_key)

if cached_result:
    print("从缓存返回结果")
    result = cached_result
else:
    print("执行新搜索")
    result = client.search(query="AAPL news", categories="news")
    cache.set(cache_key, result)

# 使用结果
print(f"找到 {result.total_results} 条结果")
```

### 专用方法

```python
# 新闻搜索
news_result = client.search_news(
    query="中美会晤",
    language="zh",
    time_range="day"
)

# 检查服务状态
if client.health_check():
    print("Searxng 服务正常")
else:
    print("Searxng 服务不可用")

# 获取支持的分类
categories = client.get_categories()
print(f"支持的分类: {categories}")
```

---

## 🔌 API 端点详解

### URL 构造规则

基础URL: `http://localhost:8888/search`

参数说明:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `q` | string | 是 | - | 搜索关键词 (URL编码) |
| `categories` | string | 否 | general | 搜索分类 |
| `language` | string | 否 | all | 语言代码 |
| `time_range` | string | 否 | 空 | 时间范围 (day/week/month/year) |
| `pageno` | integer | 否 | 1 | 页码 |
| `safesearch` | integer | 否 | 0 | 安全搜索 (0/1/2) |
| `format` | string | 否 | json | 返回格式 (json/xml) |

### 请求示例

```bash
# 基础请求
curl "http://localhost:8888/search?q=AAPL&categories=news&language=en&format=json"

# 中文新闻搜索
curl "http://localhost:8888/search?q=%E4%B8%AD%E7%BE%8E%E4%BC%9A%E6%99%A4&categories=news&language=zh&time_range=day"

# 多分类搜索
curl "http://localhost:8888/search?q=bitcoin&categories=news,general&language=en"
```

### 响应示例

```json
{
  "query": "AAPL",
  "number_of_results": 1234,
  "results": [
    {
      "title": "Apple Stock Reaches New High",
      "url": "https://example.com/news/aapl-high",
      "content": "Apple Inc. stock has reached a new all-time high...",
      "engine": "google",
      "publish_date": "2024-01-15T10:30:00Z",
      "image": "https://example.com/image.jpg"
    }
  ],
  "answers": [],
  "corrections": [],
  "infoboxes": [],
  "suggestions": [],
  "unresponsive_engines": []
}
```

---

## 🛡️ 错误处理策略

### 异常类型

```python
class SearchxngException(Exception):
    """基础异常"""
    pass

class ConnectionError(SearchxngException):
    """连接错误"""
    pass

class TimeoutError(SearchxngException):
    """超时错误"""
    pass

class InvalidParameterError(SearchxngException):
    """参数验证失败"""
    pass

class ServiceUnavailableError(SearchxngException):
    """服务不可用"""
    pass

class ParseError(SearchxngException):
    """结果解析失败"""
    pass
```

### 重试策略

```
重试条件:
- ConnectionError: 重试 3 次，延迟 1s, 2s, 4s
- TimeoutError: 重试 2 次，延迟 2s, 4s
- 5xx 错误: 重试 3 次，延迟递增

不重试条件:
- InvalidParameterError (参数错误)
- 4xx 错误 (除了 429)
- ParseError (解析错误)
```

### 降级方案

```
如果 Searxng 不可用:
1. 检查缓存是否有可用数据
2. 使用本地数据源 (local.py)
3. 尝试使用备用搜索引擎
4. 返回错误信息给用户
```

---

## 📊 性能要求

### 性能指标

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 平均响应时间 | < 2s | 单个搜索请求 |
| P95 响应时间 | < 5s | 95% 的请求在5秒内完成 |
| 缓存命中率 | > 60% | 缓存中找到结果的比例 |
| 错误率 | < 1% | 搜索失败的比例 |
| 吞吐量 | > 100 req/s | 每秒处理的请求数 |

### 优化策略

1. **连接池**: 使用 requests.Session() 复用HTTP连接
2. **缓存策略**: 根据关键词频率实现智能缓存
3. **异步请求**: 支持并发搜索多个关键词
4. **结果分页**: 按需加载，避免一次加载过多数据
5. **索引优化**: 建立缓存索引加速查询

---

## 📅 实现计划

### Phase 1: 核心功能 (周1-2)
- [ ] 搜索客户端基础实现
- [ ] 结果解析器实现
- [ ] 基础配置管理
- [ ] 单元测试

### Phase 2: 缓存和优化 (周3)
- [ ] 缓存管理器实现
- [ ] 性能优化
- [ ] 集成测试

### Phase 3: 框架集成 (周4)
- [ ] 与 SenTrading 框架集成
- [ ] 工具层包装
- [ ] 完整文档

### Phase 4: 生产就绪 (周5)
- [ ] 生产部署
- [ ] 监控和日志
- [ ] 用户文档

---

## 📚 依赖项

```python
requests>=2.28.0           # HTTP 请求
pandas>=1.5.0             # 数据处理
python-dateutil>=2.8.0    # 日期处理
lxml>=4.9.0               # HTML 解析
beautifulsoup4>=4.11.0    # HTML/XML 解析
```

---

## ✅ 验收标准

- [ ] 所有核心功能已实现
- [ ] 单元测试覆盖率 > 80%
- [ ] 集成测试通过
- [ ] 文档完整
- [ ] 性能满足指标
- [ ] 错误处理完善
- [ ] 生产部署成功
- [ ] 监控告警配置完成
