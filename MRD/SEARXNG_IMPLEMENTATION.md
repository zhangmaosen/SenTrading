# Searxng 模块实现清单

## 📋 项目概览

**项目**: SenTrading Searxng 数据获取模块  
**版本**: 1.0  
**状态**: 设计阶段  
**负责人**: AI Assistant  
**创建时间**: 2024年

---

## 🏗️ 项目结构

```
sentrading/
├── searxng/                          # Searxng 模块
│   ├── __init__.py                  # 包初始化
│   ├── config.py                    # 配置管理
│   ├── client.py                    # 搜索客户端
│   ├── parser.py                    # 结果解析器
│   ├── cache.py                     # 缓存管理
│   ├── exceptions.py                # 异常定义
│   └── utils.py                     # 工具函数
├── dataflows/
│   └── searxng.py                   # SenTrading 框架集成
├── tools/
│   └── searxng_tools.py             # 高层工具接口
├── tests/
│   ├── test_searxng_client.py       # 客户端测试
│   ├── test_searxng_parser.py       # 解析器测试
│   ├── test_searxng_cache.py        # 缓存测试
│   └── test_searxng_integration.py  # 集成测试
└── docs/
    ├── SEARXNG_MODULE_DESIGN.md     # 设计文档
    ├── SEARXNG_API.md               # API 文档
    └── SEARXNG_USAGE.md             # 使用指南
```

---

## 📝 实现任务清单

### Phase 1: 核心组件开发 (周1-2)

#### 1.1 配置管理 (searxng/config.py)
- [ ] 定义 SEARXNG_BASE_URL 常量
- [ ] 定义 CATEGORIES 字典
- [ ] 定义 LANGUAGES 字典
- [ ] 定义 TIME_RANGES 字典
- [ ] 定义 DEFAULT_PARAMS 字典
- [ ] 定义 REQUEST_CONFIG 字典
- [ ] 定义 CACHE_CONFIG 字典
- [ ] 实现环境变量加载
- [ ] 添加配置验证
- [ ] 编写配置文档

**预期代码行数**: 100-150 行

#### 1.2 异常定义 (searxng/exceptions.py)
- [ ] 定义 SearchxngException 基类
- [ ] 定义 ConnectionError 异常
- [ ] 定义 TimeoutError 异常
- [ ] 定义 InvalidParameterError 异常
- [ ] 定义 ServiceUnavailableError 异常
- [ ] 定义 ParseError 异常
- [ ] 为每个异常添加文档
- [ ] 实现异常重试决策逻辑

**预期代码行数**: 80-100 行

#### 1.3 工具函数 (searxng/utils.py)
- [ ] 实现 URL 编码函数
- [ ] 实现参数验证函数
- [ ] 实现 hash 生成函数
- [ ] 实现日期解析函数
- [ ] 实现数据清理函数
- [ ] 实现去重逻辑
- [ ] 实现重试装饰器

**预期代码行数**: 150-200 行

#### 1.4 数据结构定义 (searxng/parser.py 的前半部分)
- [ ] 定义 SearchResult dataclass
- [ ] 定义 SearchResponse dataclass
- [ ] 定义 CacheEntry dataclass
- [ ] 为每个数据结构添加 docstring
- [ ] 为每个字段添加类型注解
- [ ] 实现字段验证

**预期代码行数**: 80-120 行

#### 1.5 单元测试基础 (tests/)
- [ ] 创建测试基础设置
- [ ] 创建 mock 对象
- [ ] 创建测试数据

**预期代码行数**: 100-150 行

---

### Phase 2: 搜索客户端开发 (周2)

#### 2.1 SearchClient 类基础 (searxng/client.py)
- [ ] 实现 `__init__` 方法
- [ ] 实现参数验证逻辑
- [ ] 初始化 requests.Session()
- [ ] 设置连接超时和重试策略
- [ ] 实现 SSL 验证配置

**预期代码行数**: 100-150 行

#### 2.2 HTTP 请求方法
- [ ] 实现 `_build_url` 方法
- [ ] 实现 `_make_request` 方法
- [ ] 实现 `_handle_error` 方法
- [ ] 实现 `_retry_logic` 方法
- [ ] 添加请求日志

**预期代码行数**: 150-200 行

#### 2.3 搜索方法
- [ ] 实现 `search` 通用方法
- [ ] 实现 `search_news` 专用方法
- [ ] 实现 `search_general` 专用方法
- [ ] 实现参数验证
- [ ] 实现结果缓存检查

**预期代码行数**: 100-150 行

#### 2.4 辅助方法
- [ ] 实现 `get_categories` 方法
- [ ] 实现 `get_languages` 方法
- [ ] 实现 `health_check` 方法
- [ ] 实现 `get_status` 方法

**预期代码行数**: 50-80 行

#### 2.5 客户端单元测试
- [ ] 测试初始化
- [ ] 测试参数验证
- [ ] 测试 URL 构建
- [ ] 测试 HTTP 请求
- [ ] 测试错误处理
- [ ] 测试重试逻辑

**预期测试用例**: 20+

---

### Phase 3: 结果解析器开发 (周2-3)

#### 3.1 ResultParser 类
- [ ] 实现 `parse_response` 方法
- [ ] 实现 `extract_results` 方法
- [ ] 实现 `normalize_date` 方法
- [ ] 实现 `deduplicate` 方法
- [ ] 实现字段映射逻辑

**预期代码行数**: 200-250 行

#### 3.2 数据验证和清理
- [ ] 实现 URL 验证
- [ ] 实现标题清理
- [ ] 实现内容截断
- [ ] 实现缺失字段处理
- [ ] 实现特殊字符处理

**预期代码行数**: 100-150 行

#### 3.3 解析器单元测试
- [ ] 测试响应解析
- [ ] 测试结果提取
- [ ] 测试日期处理
- [ ] 测试去重逻辑
- [ ] 测试数据验证
- [ ] 测试错误处理

**预期测试用例**: 25+

---

### Phase 4: 缓存系统开发 (周3)

#### 4.1 CacheManager 类
- [ ] 实现 `__init__` 方法
- [ ] 创建缓存目录
- [ ] 实现 `get` 方法
- [ ] 实现 `set` 方法
- [ ] 实现 `delete` 方法
- [ ] 实现 `clear` 方法
- [ ] 实现 `is_valid` 方法
- [ ] 实现 `generate_key` 方法

**预期代码行数**: 200-250 行

#### 4.2 缓存存储实现
- [ ] 使用 JSON 格式存储
- [ ] 实现缓存文件管理
- [ ] 实现 TTL 检查
- [ ] 实现大小限制
- [ ] 实现 LRU 清理策略

**预期代码行数**: 150-200 行

#### 4.3 缓存优化
- [ ] 实现缓存索引
- [ ] 实现快速查询
- [ ] 实现批量操作
- [ ] 实现缓存统计
- [ ] 实现缓存预热

**预期代码行数**: 100-150 行

#### 4.4 缓存单元测试
- [ ] 测试缓存写入
- [ ] 测试缓存读取
- [ ] 测试 TTL 过期
- [ ] 测试去重功能
- [ ] 测试大小限制
- [ ] 测试清理策略

**预期测试用例**: 20+

---

### Phase 5: 框架集成 (周4)

#### 5.1 SenTrading 集成 (dataflows/searxng.py)
- [ ] 实现 `get_searxng_news` 函数
- [ ] 实现 `get_searxng_market_data` 函数
- [ ] 实现数据转换为 DataFrame
- [ ] 实现与路由系统的集成
- [ ] 实现降级逻辑

**预期代码行数**: 100-150 行

#### 5.2 工具层包装 (tools/searxng_tools.py)
- [ ] 实现 `get_news_by_searxng` 工具函数
- [ ] 实现 `get_global_news_by_searxng` 工具函数
- [ ] 实现参数映射
- [ ] 实现错误处理
- [ ] 实现结果格式化

**预期代码行数**: 80-120 行

#### 5.3 integration/__init__.py 更新
- [ ] 添加 searxng 模块导出
- [ ] 更新 tools/__init__.py 导出

**预期改动**: 小型

#### 5.4 集成测试
- [ ] 测试端到端流程
- [ ] 测试与其他数据源的协作
- [ ] 测试降级机制
- [ ] 测试错误处理

**预期测试用例**: 10+

---

### Phase 6: 文档和优化 (周5)

#### 6.1 文档编写
- [ ] 完成 API 文档 (SEARXNG_API.md)
- [ ] 完成使用指南 (SEARXNG_USAGE.md)
- [ ] 完成故障排除指南
- [ ] 完成最佳实践文档
- [ ] 完成性能调优指南

**预期文档**: 5+ 篇

#### 6.2 代码优化
- [ ] 性能剖析和优化
- [ ] 内存使用优化
- [ ] 网络请求优化
- [ ] 缓存效率优化

#### 6.3 监控和日志
- [ ] 实现详细日志记录
- [ ] 实现性能指标收集
- [ ] 实现监控告警
- [ ] 实现审计日志

#### 6.4 最终测试
- [ ] 全面功能测试
- [ ] 压力测试
- [ ] 长时间稳定性测试
- [ ] 兼容性测试

---

## 🔍 详细任务描述

### Task 1.1: 配置管理实现

**目标**: 创建完整的配置管理系统

**文件**: `searxng/config.py`

**需求**:
```python
# 必须实现的常量
SEARXNG_BASE_URL          # Searxng 服务地址
CATEGORIES                # 支持的搜索分类
LANGUAGES                 # 支持的语言
TIME_RANGES               # 时间范围选项
DEFAULT_PARAMS            # 默认参数
REQUEST_CONFIG            # 请求配置
CACHE_CONFIG              # 缓存配置

# 必须实现的函数
validate_category()       # 验证分类有效性
validate_language()       # 验证语言有效性
validate_time_range()     # 验证时间范围
get_config()             # 获取配置
```

**验收标准**:
- [ ] 所有常量已定义
- [ ] 所有验证函数已实现
- [ ] 环境变量可正确覆盖默认值
- [ ] 配置包含完整的文档字符串

---

### Task 2.1: SearchClient 实现

**目标**: 实现完整的搜索客户端

**文件**: `searxng/client.py`

**关键方法**:
```python
def __init__(...)              # 初始化
def search(...)                # 通用搜索
def search_news(...)           # 新闻搜索
def search_general(...)        # 通用搜索
def health_check()             # 健康检查
def get_categories()           # 获取分类列表
def get_languages()            # 获取语言列表
```

**错误处理**: 必须处理以下异常
- ConnectionError
- TimeoutError
- InvalidParameterError
- ServiceUnavailableError

**验收标准**:
- [ ] 所有方法已实现
- [ ] 参数验证完整
- [ ] 错误处理完善
- [ ] 重试逻辑正确
- [ ] 代码行数在预期范围内

---

### Task 3.1: ResultParser 实现

**目标**: 实现搜索结果解析器

**文件**: `searxng/parser.py`

**关键功能**:
```python
def parse_response()           # 解析完整响应
def extract_results()          # 提取结果列表
def normalize_date()           # 标准化日期
def deduplicate()              # 去重处理
def _validate_result()         # 验证单个结果
def _clean_text()              # 清理文本
```

**数据验证**: 必须验证
- URL 格式
- 标题非空
- 内容完整性
- 日期格式

**验收标准**:
- [ ] 支持多种 API 响应格式
- [ ] 日期处理正确
- [ ] 去重算法有效
- [ ] 所有字段正确映射

---

### Task 4.1: CacheManager 实现

**目标**: 实现缓存管理系统

**文件**: `searxng/cache.py`

**关键功能**:
```python
def get()                      # 读取缓存
def set()                      # 写入缓存
def delete()                   # 删除缓存
def clear()                    # 清空缓存
def is_valid()                 # 检查有效性
def generate_key()             # 生成缓存键
def cleanup()                  # 清理过期缓存
```

**缓存策略**:
- TTL 检查
- LRU 淘汰
- 大小限制
- 快速索引

**验收标准**:
- [ ] 缓存命中率 > 60%
- [ ] 缓存大小限制有效
- [ ] TTL 过期检查正确
- [ ] 支持并发访问

---

## 📊 代码统计预期

| 组件 | 文件 | 预期行数 | 重要性 |
|------|------|---------|--------|
| config.py | searxng/config.py | 100-150 | 高 |
| exceptions.py | searxng/exceptions.py | 80-100 | 中 |
| utils.py | searxng/utils.py | 150-200 | 中 |
| parser.py | searxng/parser.py | 280-370 | 高 |
| client.py | searxng/client.py | 250-350 | 高 |
| cache.py | searxng/cache.py | 250-350 | 高 |
| integration | dataflows/searxng.py | 100-150 | 中 |
| tools | tools/searxng_tools.py | 80-120 | 中 |
| tests | tests/ | 400-600 | 高 |
| **总计** | **8个文件** | **1700-2430** | - |

---

## ✅ 验收标准

### 代码质量
- [ ] 代码遵循 PEP 8 规范
- [ ] 所有公开方法有 docstring
- [ ] 类型注解完整
- [ ] 没有语法错误

### 功能完整性
- [ ] 所有需求已实现
- [ ] 所有方法已测试
- [ ] 所有异常已处理
- [ ] 所有边界情况已覆盖

### 性能指标
- [ ] 平均响应时间 < 2s
- [ ] 缓存命中率 > 60%
- [ ] 错误率 < 1%
- [ ] 内存使用合理

### 文档完整性
- [ ] API 文档完整
- [ ] 使用示例充分
- [ ] 部署指南清晰
- [ ] 故障排除指南详细

### 测试覆盖
- [ ] 单元测试覆盖率 > 80%
- [ ] 集成测试通过
- [ ] 压力测试通过
- [ ] 兼容性测试通过

---

## 📅 时间规划

| Phase | 任务 | 周期 | 预期完成 |
|-------|------|------|---------|
| 1 | 核心组件 | 周1-2 | 配置、异常、工具 |
| 2 | 搜索客户端 | 周2 | SearchClient 完整 |
| 3 | 结果解析 | 周2-3 | ResultParser 完整 |
| 4 | 缓存系统 | 周3 | CacheManager 完整 |
| 5 | 框架集成 | 周4 | 与 SenTrading 集成 |
| 6 | 优化文档 | 周5 | 最终优化和发布 |

---

## 🚀 快速参考

### 立即开始
```bash
# 1. 创建模块结构
mkdir -p searxng
touch searxng/__init__.py

# 2. 开始编码
# 按照 Phase 1 顺序实现组件

# 3. 运行测试
pytest tests/

# 4. 查看覆盖率
pytest --cov=searxng tests/
```

### 重要文件
- **设计文档**: `MRD/SEARXNG_MODULE_DESIGN.md`
- **实现清单**: `MRD/SEARXNG_IMPLEMENTATION.md` (本文件)
- **配置示例**: `searxng/config.py`
- **测试示例**: `tests/test_searxng_*.py`

---

## 💡 注意事项

1. **Searxng 服务**: 确保本地运行的 Searxng 实例
2. **API 端点**: 默认 `http://localhost:8888`
3. **缓存目录**: 默认 `./cache/searxng`
4. **日志记录**: 建议使用 logging 模块
5. **错误恢复**: 实现完整的降级机制

---

**版本**: 1.0  
**更新时间**: 2024年  
**负责人**: AI Assistant
