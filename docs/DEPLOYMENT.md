# SenTrading 部署指南

## 📋 前置检查清单

### 系统要求
- [ ] Python 3.7 或更高版本
- [ ] pip 包管理器
- [ ] 互联网连接（用于 API 调用）
- [ ] 足够的磁盘空间（约 500MB）

### 验证 Python 环境
```bash
python --version                 # 应该是 3.7+
pip --version                    # 查看 pip 版本
```

---

## 🔧 安装步骤

### 步骤 1: 创建虚拟环境（推荐）

```bash
# 进入项目目录
cd /home/maosen/dev/SenTrading

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 步骤 2: 升级 pip
```bash
pip install --upgrade pip
```

### 步骤 3: 安装依赖
```bash
pip install -r requirements.txt
```

### 步骤 4: 验证安装
```bash
python -c "import yfinance; import pandas; import requests; print('✓ 所有依赖安装成功')"
```

---

## 🔐 API 密钥配置

### Alpha Vantage (可选但推荐)

1. **获取 API 密钥**
   - 访问: https://www.alphavantage.co/
   - 点击 "GET FREE API KEY"
   - 填写邮箱获取免费密钥

2. **配置环境变量**
   ```bash
   # Linux/Mac:
   export ALPHA_VANTAGE_API_KEY="your_api_key_here"
   
   # Windows (cmd):
   set ALPHA_VANTAGE_API_KEY=your_api_key_here
   
   # Windows (PowerShell):
   $env:ALPHA_VANTAGE_API_KEY="your_api_key_here"
   ```

3. **验证配置**
   ```bash
   python -c "import os; print('✓ API Key configured' if os.getenv('ALPHA_VANTAGE_API_KEY') else '✗ Not configured')"
   ```

### OpenAI (可选，需要付费账户)

1. **获取 API 密钥**
   - 访问: https://platform.openai.com/api-keys
   - 创建新的 API 密钥
   - 复制密钥

2. **配置环境变量**
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```

---

## ✅ 验证部署

### 1. 验证导入
```python
# 测试基础导入
python << 'EOF'
try:
    from tools import get_stock_data, get_indicators, get_fundamentals
    from dataflows import get_config, set_config
    print("✓ 所有导入成功")
except ImportError as e:
    print(f"✗ 导入失败: {e}")
EOF
```

### 2. 验证配置系统
```python
python << 'EOF'
from dataflows import get_config, set_config

# 获取默认配置
config = get_config()
print("✓ 默认配置:")
for key, value in config.get('data_vendors', {}).items():
    print(f"  - {key}: {value}")

# 测试配置更新
set_config({
    "data_vendors": {
        "core_stock_apis": "yfinance"
    }
})
print("✓ 配置更新成功")
EOF
```

### 3. 验证数据获取 (可选 - 需要网络)
```python
python << 'EOF'
from tools import get_stock_data

try:
    # 获取最近1天的数据
    data = get_stock_data("AAPL", "2024-01-01", "2024-01-02")
    print("✓ 数据获取成功")
    print(f"  数据行数: {len(data)}")
except Exception as e:
    print(f"⚠ 数据获取失败 (可能是网络问题): {e}")
EOF
```

---

## 📁 文件结构验证

运行以下命令验证项目结构:

```bash
# 检查关键文件
test -f dataflows/__init__.py && echo "✓ dataflows/__init__.py" || echo "✗ dataflows/__init__.py"
test -f dataflows/config.py && echo "✓ dataflows/config.py" || echo "✗ dataflows/config.py"
test -f dataflows/interface.py && echo "✓ dataflows/interface.py" || echo "✗ dataflows/interface.py"
test -f tools/__init__.py && echo "✓ tools/__init__.py" || echo "✗ tools/__init__.py"
test -f tools/core_stock_tools.py && echo "✓ tools/core_stock_tools.py" || echo "✗ tools/core_stock_tools.py"
test -f example.py && echo "✓ example.py" || echo "✗ example.py"
test -f requirements.txt && echo "✓ requirements.txt" || echo "✗ requirements.txt"
```

---

## 🧪 运行示例

### 运行所有示例
```bash
python example.py
```

### 运行特定示例
```python
python << 'EOF'
from example import *

# 示例 1: 显示默认配置
print("=" * 50)
print("示例 1: 默认配置")
print("=" * 50)
example_1_default_config()

# 示例 2: 自定义配置
print("\n" + "=" * 50)
print("示例 2: 自定义配置")
print("=" * 50)
example_2_custom_config()
EOF
```

---

## 🐛 故障排除

### 问题 1: 导入错误 "No module named 'yfinance'"

**解决方案**:
```bash
pip install -r requirements.txt
# 或单独安装:
pip install yfinance
```

### 问题 2: API 限流错误

**症状**: 收到 "API call frequency too high" 错误

**解决方案**:
- Alpha Vantage 免费版每分钟限制 60 请求
- 增加 API 调用之间的延迟
- 升级到付费计划以获得更高限制
- 使用备用数据源（YFinance 无限制）

### 问题 3: API 密钥无效

**症状**: "Invalid API Key" 错误

**解决方案**:
```bash
# 1. 验证环境变量是否设置
echo $ALPHA_VANTAGE_API_KEY

# 2. 检查密钥是否正确
# 重新从网站复制并设置

# 3. 重启终端/IDE 以应用环境变量

# 4. 如果问题持续，尝试禁用该数据源
from dataflows import set_config
set_config({
    "data_vendors": {
        "core_stock_apis": "yfinance"  # 使用免费数据源
    }
})
```

### 问题 4: 网络连接问题

**症状**: 连接超时或无网络

**解决方案**:
- 检查互联网连接
- 使用本地缓存数据源
- 检查防火墙/代理设置

```bash
# 测试网络连接
ping -c 1 8.8.8.8  # Linux/Mac
ping -n 1 8.8.8.8  # Windows
```

### 问题 5: 数据获取为空

**症状**: 收到空数据集

**解决方案**:
- 验证股票代码是否正确（如 "AAPL" 而不是 "Apple"）
- 检查日期范围是否有效
- 某些股票可能没有所有指标的数据

---

## 📊 性能优化

### 1. 减少 API 调用
```python
from dataflows import set_config

# 配置单一主要数据源以减少故障转移
set_config({
    "data_vendors": {
        "core_stock_apis": "yfinance",  # 只用主源
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "local"  # 使用本地缓存
    }
})
```

### 2. 使用本地缓存
```python
from tools import get_stock_data

# 对于回测，使用本地缓存更快
from dataflows import set_config
set_config({
    "data_vendors": {
        "core_stock_apis": "local"  # 最快
    }
})
data = get_stock_data("AAPL", ...)
```

### 3. 批量操作
```python
# 而不是循环调用，一次性处理多个符号
symbols = ["AAPL", "GOOGL", "MSFT"]
data_dict = {}
for symbol in symbols:
    data_dict[symbol] = get_stock_data(symbol, ...)
```

---

## 📈 监控和日志

### 启用调试日志
```python
import logging

# 启用详细日志
logging.basicConfig(level=logging.DEBUG)

# 使用工具时会显示详细调试信息
from tools import get_stock_data
data = get_stock_data("AAPL", ...)  # 将显示详细的调试输出
```

### 常见日志消息

| 日志 | 含义 |
|------|------|
| `[PRIMARY] Trying yfinance` | 正在尝试主数据源 |
| `[FALLBACK] Trying alpha_vantage` | 尝试降级数据源 |
| `✓ Success` | 数据获取成功 |
| `✗ Failed` | 数据获取失败 |

---

## 🚀 生产部署

### Docker 部署 (可选)

创建 `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
CMD ["python"]
```

构建和运行:
```bash
docker build -t sentrading .
docker run -it -e ALPHA_VANTAGE_API_KEY=your_key sentrading
```

### 环境变量管理

创建 `.env` 文件:
```bash
ALPHA_VANTAGE_API_KEY=your_key
OPENAI_API_KEY=your_key
LOG_LEVEL=INFO
```

加载环境变量:
```python
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
```

---

## 📞 支持资源

### 文档
- [README.md](README.md) - 项目概览
- [QUICKSTART.md](QUICKSTART.md) - 快速开始
- [ARCHITECTURE.md](ARCHITECTURE.md) - 架构设计
- [PROJECT_STATUS.md](PROJECT_STATUS.md) - 项目状态

### 外部资源
- [YFinance 文档](https://github.com/ranaroussi/yfinance)
- [Alpha Vantage API](https://www.alphavantage.co/documentation/)
- [Python 虚拟环境](https://docs.python.org/3/tutorial/venv.html)

---

## ✅ 部署检查清单

在将 SenTrading 部署到生产环境前，请完成以下检查:

- [ ] Python 版本 >= 3.7
- [ ] 所有依赖已安装 (`pip install -r requirements.txt`)
- [ ] API 密钥已配置（如需要）
- [ ] 导入测试通过
- [ ] 配置系统验证通过
- [ ] 至少一个数据源可用
- [ ] 日志配置就绪
- [ ] 错误处理测试完成
- [ ] 性能基准测试完成
- [ ] 备份和恢复程序就绪

---

**部署日期**: ____________________  
**部署人员**: ____________________  
**环境**: ☐ 开发 ☐ 测试 ☐ 生产  
**状态**: ☐ 成功 ☐ 需要调整 ☐ 失败  

---

*最后更新: 2024年*
