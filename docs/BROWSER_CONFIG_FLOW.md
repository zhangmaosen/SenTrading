# 浏览器搜索配置调用流程

## 配置定义位置

### 1. **配置源头** (`config.py`)

```python
# 第 28-31 行：环境变量和默认值
BROWSER_USE_ENABLE = os.getenv("BROWSER_USE_ENABLE", "false").lower() == "true"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://100.103.46.96:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3-coder:30b")

# 第 34-44 行：浏览器配置字典
BROWSER_SEARCH_CONFIG = {
    "ollama_host": OLLAMA_HOST,
    "ollama_model": OLLAMA_MODEL,
    "browser_use_enable": BROWSER_USE_ENABLE,
    "browser_timeout": 30,
    "max_retries": 3,
    "timeout": 30,
    "headless": True,
    "width": 1280,
    "height": 720,
}

# 第 143-150 行：配置获取函数
def get_browser_search_config() -> Dict[str, Any]:
    """Get browser search configuration"""
    return Config.BROWSER_SEARCH_CONFIG.copy()
```

---

## 调用链路

### 方案 1: 通过 `tools/browser_search_tools.py` 调用

```
用户代码
    ↓
from tools.browser_search_tools import get_browser_google_search
    ↓
get_browser_google_search(query, start_date, end_date, max_results)
    │ (第 41 行)
    ├─→ config = get_browser_search_config()
    │   └─→ config.py 中获取 BROWSER_SEARCH_CONFIG
    │
    ├─→ ollama_host = config.get("ollama_host")
    ├─→ ollama_model = config.get("ollama_model")
    │
    └─→ await search_google(
            query=query,
            ollama_host=ollama_host,
            ollama_model=ollama_model,
            max_results=max_results
        )
        (从 dataflows/browser_search.py 导入)
```

### 方案 2: 直接使用 `dataflows/browser_search.py` 中的全局函数

```
用户代码
    ↓
from dataflows.browser_search import search_google
    ↓
await search_google(
    query=query,
    start_date=start_date,
    end_date=end_date,
    ollama_host="...",      # 需要手动传递
    ollama_model="...",
    max_results=max_results
)
    ↓
BrowserSearchAgent(
    ollama_host=ollama_host,
    ollama_model=ollama_model
)
    ↓
ChatOllama(
    host=self.ollama_host,
    model=self.ollama_model
)
```

---

## 调用位置总结

### 📍 配置被使用的文件

| 文件 | 位置 | 用途 |
|------|------|------|
| `tools/browser_search_tools.py` | 第 41, 89 行 | 获取 Ollama 主机和模型配置 |
| `examples/test_browser_search_tools.py` | 第 29, 84 行 | 测试配置加载 |
| `examples/test_browser_search_actual.py` | 间接使用 | 调用 `get_browser_google_search` |

### 📍 具体调用代码

#### 1️⃣ `tools/browser_search_tools.py` (第 40-50 行)

```python
async def get_browser_google_search(...):
    try:
        # 获取配置
        config = get_browser_search_config()  # ← 调用配置
        ollama_host = config.get("ollama_host")
        ollama_model = config.get("ollama_model")
        
        # 使用配置调用搜索函数
        result = await search_google(
            query=query,
            start_date=start_date,
            end_date=end_date,
            ollama_host=ollama_host,           # ← 使用配置
            ollama_model=ollama_model,         # ← 使用配置
            max_results=max_results
        )
```

#### 2️⃣ `tools/browser_search_tools.py` (第 85-100 行)

```python
async def get_browser_stock_news(...):
    try:
        # 获取配置
        config = get_browser_search_config()  # ← 调用配置
        ollama_host = config.get("ollama_host")
        ollama_model = config.get("ollama_model")
        
        # 使用配置调用搜索函数
        result = await search_stock_news(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            ollama_host=ollama_host,           # ← 使用配置
            ollama_model=ollama_model,         # ← 使用配置
            max_results=max_results
        )
```

#### 3️⃣ `examples/test_browser_search_actual.py` (第 37 行)

```python
async def test_bawang_chaiji_search():
    # ...
    results = await get_browser_google_search(
        query="霸王茶姬 新闻",
        start_date=last_year_start,
        end_date=last_year_end,
        max_results=10
    )
    # ← 这里自动使用了 config.py 中的配置
```

---

## 配置优先级（从高到低）

1. **环境变量** (`.env` 或系统环境变量)
   ```bash
   OLLAMA_HOST=http://100.103.46.96:11434
   OLLAMA_MODEL=qwen3-coder:30b
   ```

2. **`config.py` 中的默认值**
   ```python
   OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://100.103.46.96:11434")
   ```

---

## 完整的执行流程图

```
test_browser_search_actual.py
    │
    ├─→ await get_browser_google_search(...)
    │   (tools/browser_search_tools.py)
    │
    ├─→ config = get_browser_search_config()
    │   (config.py)
    │
    ├─→ await search_google(
    │       query="霸王茶姬 新闻",
    │       ollama_host="http://100.103.46.96:11434",  ← 从配置获得
    │       ollama_model="qwen3-coder:30b"            ← 从配置获得
    │   )
    │   (dataflows/browser_search.py)
    │
    ├─→ BrowserSearchAgent(
    │       ollama_host="http://100.103.46.96:11434",
    │       ollama_model="qwen3-coder:30b"
    │   )
    │   (dataflows/browser_search.py)
    │
    ├─→ ChatOllama(
    │       host="http://100.103.46.96:11434",
    │       model="qwen3-coder:30b"
    │   )
    │   (browser-use package)
    │
    └─→ Agent(task=..., llm=llm)
        (browser-use package 的浏览器自动化)
```

---

## 总结

| 要素 | 位置 |
|------|------|
| **配置定义** | `config.py` 中的 `BROWSER_SEARCH_CONFIG` 字典 |
| **配置获取** | `get_browser_search_config()` 函数 |
| **配置使用** | `tools/browser_search_tools.py` 中的两个异步函数 |
| **最终执行** | `dataflows/browser_search.py` 中的 `BrowserSearchAgent` 类 |

**关键点**：配置一旦在 `config.py` 中定义，就通过 `get_browser_search_config()` 函数被 `tools` 层调用，然后传递给 `dataflows` 层实际使用。
