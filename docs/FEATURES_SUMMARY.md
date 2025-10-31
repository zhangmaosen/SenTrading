# SenTrading Searxng 模块功能总结

## 核心功能

SenTrading Searxng 模块是一个完整的搜索数据采集和处理框架，包含以下主要功能：

### 1. 搜索 (Search)

**模块**: `searxng.client.SearchClient`

- 📝 通过 Searxng 执行多搜索引擎搜索
- 🌐 支持多个分类（general, news, images, 等）
- 🗣️ 支持 100+ 语言
- ⚙️ 可配置搜索参数（分页、安全搜索、时间范围等）

**示例**:
```python
from searxng import SearchClient

client = SearchClient()
html = client.search(
    query="中美最新会晤",
    categories="general",
    language="zh"
)
```

### 2. HTML 解析 (HTML Parsing)

**模块**: `searxng.html_parser.HTMLResultParser`

- 🔍 从 HTML 中提取搜索结果
- 📋 提取标题、URL、摘要、发布时间、搜索引擎
- 🛡️ 自动处理 HTML 转义和特殊字符
- ✨ 批量解析 38+ 搜索结果

**示例**:
```python
from searxng.html_parser import extract_search_results

parsed = extract_search_results(html)
results = parsed["results"]  # 列表
stats = parsed["stats"]      # 统计信息
```

### 3. 网页爬取 (Web Crawling)

**模块**: `searxng.crawler.WebContentCrawler`

- 🕷️ 获取搜索结果链接的网页正文内容
- ⏱️ 可配置请求超时和延迟
- 🔄 批量爬取多个 URL
- 🛡️ 自动处理字符编码和 HTML 标签

**示例**:
```python
from searxng.crawler import enrich_search_results

enriched = enrich_search_results(
    results,
    crawl=True,
    delay=1.0  # 每个请求间隔 1 秒
)
```

### 4. 数据存储 (Data Storage)

**模块**: `searxng.storage.DataStorageManager`

- 💾 支持 4 种格式保存：JSON、CSV、Markdown、TXT
- 📊 包含完整的元数据和页面内容
- 🏷️ 自动添加时间戳和搜索关键词
- 📁 灵活的输出目录管理

**支持的格式**:
- **JSON**: 结构化数据，易于编程处理
- **CSV**: 表格格式，易于 Excel 导入
- **Markdown**: 格式化文档，适合阅读和共享
- **TXT**: 纯文本，内容预览

**示例**:
```python
from searxng.storage import DataStorageManager

storage = DataStorageManager("output")

# 保存单个格式
storage.save_json(results, "results.json")
storage.save_csv(results, "results.csv")

# 保存所有格式
files = storage.save_all_formats(results, query="中美最新会晤")
```

## 完整工作流

```
用户查询
   ↓
[1] 搜索 (SearchClient.search)
   ↓ 返回 HTML 页面
[2] 解析 (HTMLResultParser.parse_results)
   ↓ 返回结果列表 [title, url, content, engine, ...]
[3] 爬取 (WebContentCrawler.get_contents_batch)
   ↓ 返回各链接的页面内容 [page_content, ...]
[4] 存储 (DataStorageManager.save_*)
   ↓
本地文件 (JSON/CSV/Markdown/TXT)
```

## 使用场景

### 场景 1: 快速搜索和查看

```python
from searxng import SearchClient
from searxng.html_parser import extract_search_results

client = SearchClient()
html = client.search(query="Python 教程", categories="general")
results = extract_search_results(html)["results"]

for r in results[:5]:
    print(f"{r['title']}\n{r['url']}\n")
```

### 场景 2: 爬取全文并保存为 JSON

```python
from searxng.crawler import enrich_search_results
from searxng.storage import save_results

enriched = enrich_search_results(results[:10], crawl=True)
save_results(enriched, query="Python 教程", format="json")
```

### 场景 3: 批量采集报告数据

```python
queries = ["AI 应用", "区块链", "量子计算"]
all_results = []

for q in queries:
    html = client.search(query=q)
    results = extract_search_results(html)["results"][:5]
    for r in results:
        r["search_query"] = q
    all_results.extend(results)

storage = DataStorageManager("research")
storage.save_csv(all_results, "research_data.csv")
```

### 场景 4: 生成研究报告

```python
enriched = enrich_search_results(results, crawl=True)

storage = DataStorageManager("reports")
storage.save_markdown(
    enriched,
    "report.md",
    query="中美关系分析"
)
storage.save_txt(enriched, "report.txt")
```

## 模块结构

```
searxng/
├── __init__.py          # 包导出
├── client.py           # 搜索客户端
├── config.py           # 配置管理
├── exceptions.py       # 异常定义
├── html_parser.py      # HTML 解析
├── crawler.py          # 网页爬虫
├── storage.py          # 数据存储
├── parser.py           # 数据结构和解析
├── cache.py            # 缓存管理
└── utils.py            # 工具函数
```

## 测试和示例

### 测试文件

- `tests/test_general_search.py` - 基础搜索测试
- `tests/test_search_and_crawl.py` - 搜索 + 爬取 + 保存完整流程
- `tests/example_usage.py` - 5 个使用示例

### 运行测试

```bash
# 基础搜索测试
python tests/test_general_search.py

# 完整流程测试
python tests/test_search_and_crawl.py

# 所有示例
python tests/example_usage.py
```

## 关键特性

### ✅ 已实现

- ✓ 多搜索引擎集成（通过 Searxng）
- ✓ HTML 结果解析
- ✓ 网页内容爬取
- ✓ 多格式数据导出
- ✓ 元数据提取（发布时间、搜索引擎等）
- ✓ 自动字符编码处理
- ✓ 错误处理和日志记录
- ✓ 模块化设计

### 🚀 可扩展性

- 支持自定义数据处理管道
- 可配置的爬虫参数
- 灵活的存储格式
- 易于集成其他数据源

## 输出示例

### JSON 格式
```json
[
  {
    "title": "...",
    "url": "...",
    "content": "...",
    "engine": "brave",
    "publish_date": "2023年11月16日",
    "page_content": "..."
  }
]
```

### CSV 格式
```csv
title,url,content,engine,publish_date,page_content
...
```

### Markdown 格式
```markdown
# 搜索结果: ...

## [1] 标题

**链接:** [URL](URL)

**元数据:**
- 引擎: engine
- 发布时间: date

**摘要:**
content

**页面内容:**
page_content
```

## 配置和优化

### 性能优化

- 🚀 **并发爬取**: 支持批量 URL 请求
- ⏱️ **延迟控制**: 可配置请求间隔（避免被封）
- 💾 **内容长度限制**: 默认 5000 字符
- 🔄 **重试机制**: 自动处理超时和连接错误

### 配置选项

```python
# 搜索配置
client = SearchClient(
    base_url="http://localhost:8888",
    timeout=10,
    max_retries=3
)

# 爬虫配置
crawler = WebContentCrawler(
    timeout=10,
    max_length=5000
)

# 存储配置
storage = DataStorageManager(
    output_dir="output"
)
```

## 常见问题

### Q: 如何处理大量搜索结果？

A: 使用批量接口和适当的延迟：
```python
enriched = enrich_search_results(
    results,
    crawl=True,
    delay=1.0  # 增加延迟
)
```

### Q: 如何只保存特定字段？

A: 使用 CSV 的 fields 参数：
```python
storage.save_csv(
    results,
    fields=["title", "url", "engine"]
)
```

### Q: 如何处理爬取失败？

A: 检查返回的 `page_content` 是否为 None：
```python
for r in results:
    if r["page_content"]:
        print(f"成功: {r['title']}")
    else:
        print(f"失败: {r['title']}")
```

## 贡献和改进

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License
