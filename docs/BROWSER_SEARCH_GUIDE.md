# Browser Search Module

基于 browser-use 和本地 Ollama LLM 的网络搜索数据采集模块。

## 功能

该模块提供了以下功能：

1. **Google 搜索** - 使用浏览器自动化进行 Google 搜索
2. **日期范围过滤** - 支持指定时间范围的搜索
3. **股票新闻搜索** - 专门针对股票相关新闻的搜索
4. **本地 LLM 集成** - 使用本地 Ollama 运行的 LLM 进行智能搜索任务

## 依赖

```bash
pip install browser-use
```

## 环境配置

在 `.env` 文件中配置以下变量：

```env
# Ollama 配置
OLLAMA_HOST=localhost:11434
OLLAMA_MODEL=qwen2:latest
```

## 使用方式

### 方式 1: 直接调用便捷函数

```python
import asyncio
from dataflows.browser_search import search_google, search_stock_news

async def main():
    # Google 搜索
    result = await search_google(
        query="Python web scraping",
        max_results=5
    )
    print(result)
    
    # 带日期范围的搜索
    result = await search_google(
        query="TSLA stock",
        start_date="2024-06-01",
        end_date="2024-06-30",
        max_results=5
    )
    print(result)
    
    # 股票新闻搜索
    result = await search_stock_news(
        symbol="AAPL",
        start_date="2024-01-01",
        end_date="2024-01-31",
        max_results=5
    )
    print(result)

asyncio.run(main())
```

### 方式 2: 使用 BrowserSearchAgent 类

```python
import asyncio
from dataflows.browser_search import BrowserSearchAgent

async def main():
    # 初始化 Agent
    agent = BrowserSearchAgent(
        ollama_host="localhost:11434",
        ollama_model="qwen2:latest"
    )
    
    # 执行搜索
    result = await agent.search_google(
        query="machine learning",
        max_results=5
    )
    print(result)

asyncio.run(main())
```

### 方式 3: 通过 tools 模块调用

```python
from tools.browser_search_tools import get_browser_google_search, get_browser_stock_news

# Google 搜索
result = get_browser_google_search(
    query="Python programming",
    max_results=5
)
print(result)

# 股票新闻搜索
result = get_browser_stock_news(
    symbol="MSFT",
    start_date="2024-01-01",
    end_date="2024-01-31",
    max_results=5
)
print(result)
```

## 搜索语法

### Google 搜索日期范围

支持以下 Google 搜索语法：

- `after:YYYY-MM-DD` - 查找在指定日期之后的内容
- `before:YYYY-MM-DD` - 查找在指定日期之前的内容
- `after:YYYY before:YYYY` - 指定年份范围
- `after:YYYY-MM before:YYYY-MM` - 指定月份范围

示例：
```python
# 搜索 2024 年 6 月的 Tesla 新闻
result = await search_google(
    query="TSLA news",
    start_date="2024-06-01",
    end_date="2024-06-30"
)
```

## API 文档

### BrowserSearchAgent 类

#### 初始化

```python
agent = BrowserSearchAgent(
    ollama_host: str = "localhost:11434",
    ollama_model: str = "qwen2:latest",
    timeout: int = 300
)
```

**参数：**
- `ollama_host`: Ollama 服务器地址和端口
- `ollama_model`: 使用的 Ollama 模型名称
- `timeout`: 任务执行超时时间（秒）

#### 方法

##### search_google()

```python
result = await agent.search_google(
    query: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    max_results: int = 10
)
```

**参数：**
- `query`: 搜索查询词
- `start_date`: 开始日期（YYYY-MM-DD 格式）
- `end_date`: 结束日期（YYYY-MM-DD 格式）
- `max_results`: 最大结果数量

**返回：** 包含搜索结果的字典

##### search_news()

```python
result = await agent.search_news(
    query: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    max_results: int = 10
)
```

用于搜索新闻文章。

##### search_stock_news()

```python
result = await agent.search_stock_news(
    symbol: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    max_results: int = 10
)
```

用于搜索股票相关新闻。

## 返回格式

所有搜索方法都返回以下格式的字典：

```python
{
    "status": "success|error|timeout",
    "task": "执行的任务描述",
    "result": "搜索结果内容",
    "timestamp": "2024-01-01T12:00:00.000000",
    "error": "错误信息（如果有）"
}
```

## 错误处理

```python
try:
    result = await search_google(query="Python")
    if result['status'] == 'success':
        print(result['result'])
    elif result['status'] == 'timeout':
        print(f"搜索超时: {result['error']}")
    else:
        print(f"搜索失败: {result['error']}")
except Exception as e:
    print(f"异常: {e}")
```

## 注意事项

1. **Ollama 服务** - 确保 Ollama 服务正在运行
2. **模型可用** - 确保指定的模型已下载
3. **浏览器** - browser-use 需要可用的浏览器（Chrome/Firefox）
4. **超时设置** - 复杂搜索任务可能需要较长时间
5. **网络连接** - 需要稳定的网络连接

## 示例运行

```bash
# 运行示例代码
python examples/browser_search_examples.py
```

## 参考

- [browser-use 文档](https://docs.browser-use.com/introduction)
- [Ollama 文档](https://ollama.ai)
- [Google 高级搜索语法](https://support.google.com/websearch/answer/2466433)

## 集成架构

该模块集成到 SenTrading 项目的架构中：

```
tools/browser_search_tools.py  (同步接口)
    ↓
dataflows/browser_search.py    (异步实现)
    ↓
BrowserSearchAgent + ChatOllama (browser-use 框架)
```

## 常见问题

### Q: 如何改变 Ollama 模型？
A: 修改 `.env` 文件中的 `OLLAMA_MODEL` 变量或在初始化时指定：
```python
agent = BrowserSearchAgent(ollama_model="your-model:tag")
```

### Q: 搜索超时了怎么办？
A: 增加 timeout 参数：
```python
agent = BrowserSearchAgent(timeout=600)  # 10分钟
```

### Q: 如何添加自定义搜索任务？
A: 使用 `_run_agent()` 方法：
```python
result = await agent._run_agent("自定义任务描述")
```
