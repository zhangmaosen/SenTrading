使用 browser use agent 加本地ollama llm来获取数据。这个是browser use的项目文档：https://docs.browser-use.com/introduction


这是我写一个example：
```python
from browser_use import Agent, ChatBrowserUse
from dotenv import load_dotenv
import asyncio
from browser_use import Agent, ChatOllama


load_dotenv()

async def main():
    llm = ChatOllama(host="100.103.46.96",model="qwen3-coder:30b")
    task = "使用google搜索引擎搜索tsla，需要指定日期范围在2024年6月"
    task = task + '''\n使用 before: 和 after: 语法
after:YYYY-MM-DD：查找在指定日期之后发布的内容。
例如，搜索 after:2022 将查找在 2022 年之后的信息。
before:YYYY-MM-DD：查找在指定日期之前发布的内容。
例如，搜索 before:2022-06 将查找 2022 年 6 月之前的信息。
您可以同时使用这两个指令来缩小搜索范围。
例如，搜索 探病安排 after:2022 before:2023 可以找到在 2022 年和 2023 年发布的相关信息。'''
    agent = Agent(task=task, llm=llm)
    await agent.run()

if __name__ == "__main__":
    asyncio.run(main())