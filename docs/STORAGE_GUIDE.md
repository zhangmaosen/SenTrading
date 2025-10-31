## 数据保存功能

将搜索结果和爬取内容保存到本地文件，支持多种格式。

### 快速开始

```python
from searxng import SearchClient
from searxng.html_parser import extract_search_results
from searxng.crawler import enrich_search_results
from searxng.storage import DataStorageManager

# 1. 搜索
client = SearchClient()
html = client.search(query="中美最新会晤", categories="general", language="zh")

# 2. 解析结果
parsed = extract_search_results(html)
results = parsed["results"]

# 3. 爬取内容（可选）
enriched_results = enrich_search_results(results[:3], crawl=True, delay=1.0)

# 4. 保存数据
storage = DataStorageManager("output")
files = storage.save_all_formats(enriched_results, query="中美最新会晤")

# 查看保存的文件
for fmt, filepath in files.items():
    print(f"{fmt}: {filepath}")
```

### 支持的格式

#### 1. JSON 格式

最结构化的格式，包含所有字段的完整信息。

```python
storage = DataStorageManager("output")
filepath = storage.save_json(results, "results.json")
```

**JSON 文件示例：**
```json
[
  {
    "title": "重要新闻_中华人民共和国外交部",
    "url": "https://www.mfa.gov.cn/zyxw/202311/t20231116_11181125.shtml",
    "content": "当地时间2023年11月15日，国家主席习近平...",
    "engine": "brave",
    "publish_date": "2023年11月16日",
    "page_content": "重要新闻_中华人民共和国外交部 English Français..."
  }
]
```

#### 2. CSV 格式

表格格式，易于导入 Excel 或数据库。

```python
# 保存所有字段
filepath = storage.save_csv(results, "results.csv")

# 只保存特定字段
fields = ["title", "url", "engine"]
filepath = storage.save_csv(results, "results.csv", fields=fields)
```

**CSV 文件示例：**
```csv
title,url,content,engine,publish_date,page_content
重要新闻_中华人民共和国外交部,https://www.mfa.gov.cn/zyxw/202311/t20231116_11181125.shtml,当地时间2023年11月15日...,brave,2023年11月16日,重要新闻_中华人民共和国外交部 English...
```

#### 3. Markdown 格式

格式化的文档，包含完整的元数据和内容。

```python
filepath = storage.save_markdown(
    results,
    "results.md",
    query="中美最新会晤"
)
```

**Markdown 文件示例：**
```markdown
# 搜索结果: 中美最新会晤

**总计:** 3 条结果
**生成时间:** 2025-10-30 21:44:56

---

## [1] 重要新闻_中华人民共和国外交部

**链接:** [https://www.mfa.gov.cn/...](https://www.mfa.gov.cn/...)

**元数据:**
- 引擎: `brave`
- 发布时间: 2023年11月16日

**摘要:**

当地时间2023年11月15日，国家主席习近平在美国旧金山...

**页面内容:**

重要新闻_中华人民共和国外交部 English Français...
```

#### 4. 纯文本格式

易读的文本格式，包含前 300 字的页面内容预览。

```python
filepath = storage.save_txt(results, "results.txt", query="中美最新会晤")
```

**文本文件示例：**
```
搜索结果: 中美最新会晤
================================================================================

总计: 3 条结果
生成时间: 2025-10-30 21:44:56

[1] 重要新闻_中华人民共和国外交部
--------------------------------------------------------------------------------
URL: https://www.mfa.gov.cn/zyxw/202311/t20231116_11181125.shtml
引擎: brave
发布时间: 2023年11月16日

摘要:
当地时间2023年11月15日，国家主席习近平在美国旧金山...
```

### 便利函数

使用 `save_results()` 函数快速保存：

```python
from searxng.storage import save_results

# 保存为单个格式
save_results(results, query="中美最新会晤", format="json")
save_results(results, query="中美最新会晤", format="csv")
save_results(results, query="中美最新会晤", format="markdown")

# 保存所有格式
save_results(results, query="中美最新会晤", format="all")
```

### 完整工作流示例

参考 `tests/example_usage.py` 中的示例：

- **示例 1**: 简单搜索
- **示例 2**: 搜索 + 爬取内容  
- **示例 3**: 完整工作流（搜索 → 爬取 → 保存）
- **示例 4**: 批量搜索多个关键词
- **示例 5**: 自定义存储格式

运行示例：
```bash
python tests/example_usage.py
```

### API 参考

#### DataStorageManager 类

```python
manager = DataStorageManager(output_dir="output")

# 保存 JSON
filepath = manager.save_json(data, filename="results.json")

# 保存 CSV
filepath = manager.save_csv(data, filename="results.csv", fields=None)

# 保存 Markdown
filepath = manager.save_markdown(data, filename="results.md", query=None)

# 保存纯文本
filepath = manager.save_txt(data, filename="results.txt", query=None)

# 保存所有格式
files = manager.save_all_formats(data, query=None, basename=None)

# 列出输出目录中的文件
files = manager.list_files()
```

#### 参数说明

- `data` (List[Dict]): 搜索结果数据
- `filename` (str): 文件名，默认使用时间戳生成
- `query` (str): 搜索关键词，用于生成标题
- `fields` (List[str]): CSV 字段列表
- `output_dir` (str): 输出目录路径

### 文件位置

所有输出文件默认保存到 `output/` 目录。可以通过创建 `DataStorageManager` 时指定不同的路径：

```python
# 保存到自定义目录
storage = DataStorageManager("my_output_dir")
```

### 注意事项

1. **时间戳**: 默认文件名包含时间戳，便于区分不同时间的搜索结果
2. **编码**: 所有文件均使用 UTF-8 编码
3. **大小限制**: 爬取内容默认限制为 5000 字符
4. **并发**: 建议在爬取内容时设置合理的延迟（delay），避免被服务器封禁
