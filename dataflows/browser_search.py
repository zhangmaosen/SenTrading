"""
Browser Use Agent for web search data retrieval using local Ollama LLM.
Based on browser-use documentation: https://docs.browser-use.com/introduction
"""

import asyncio
import os
from typing import Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

try:
    from browser_use import Agent, ChatOllama
except ImportError:
    raise ImportError("browser-use package not installed. Install with: pip install browser-use")


class BrowserSearchAgent:
    """
    Agent for searching web data using browser automation and local Ollama LLM.
    """
    
    def __init__(
        self, 
        ollama_host: str = "localhost:11434",
        ollama_model: str = "qwen2:latest",
        timeout: int = 300
    ):
        """
        Initialize the Browser Search Agent.
        
        Args:
            ollama_host: Ollama server host and port (default: localhost:11434)
            ollama_model: Ollama model name (default: qwen2:latest)
            timeout: Task timeout in seconds (default: 300)
        """
        self.ollama_host = ollama_host
        self.ollama_model = ollama_model
        self.timeout = timeout
        self.llm = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the ChatOllama LLM"""
        try:
            self.llm = ChatOllama(
                host=self.ollama_host,
                model=self.ollama_model
            )
        except Exception as e:
            raise RuntimeError(f"Failed to initialize ChatOllama: {str(e)}")
    
    async def search_google(
        self,
        query: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Search Google with optional date range filtering.
        
        Args:
            query: Search query
            start_date: Start date in YYYY-MM-DD format (optional)
            end_date: End date in YYYY-MM-DD format (optional)
            max_results: Maximum number of results to retrieve
        
        Returns:
            Dictionary containing search results and metadata
        """
        # Build the search task
        task = f"使用Google搜索引擎搜索: {query}"
        
        if start_date or end_date:
            task += "\n\n使用以下Google搜索语法指定日期范围:"
            task += "\n- after:YYYY-MM-DD：查找在指定日期之后发布的内容"
            task += "\n- before:YYYY-MM-DD：查找在指定日期之前发布的内容"
            
            if start_date and end_date:
                task += f"\n搜索日期范围: after:{start_date} before:{end_date}"
            elif start_date:
                task += f"\n搜索日期范围: after:{start_date}"
            elif end_date:
                task += f"\n搜索日期范围: before:{end_date}"
        
        task += f"\n\n请获取最多 {max_results} 个搜索结果。"
        task += "\n返回的结果应包括：标题、URL、摘要等信息。"
        
        return await self._run_agent(task)
    
    async def search_news(
        self,
        query: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Search for news articles with optional date range.
        
        Args:
            query: Search query for news
            start_date: Start date in YYYY-MM-DD format (optional)
            end_date: End date in YYYY-MM-DD format (optional)
            max_results: Maximum number of results to retrieve
        
        Returns:
            Dictionary containing news search results
        """
        task = f"在新闻网站上搜索相关信息: {query}"
        
        if start_date or end_date:
            task += "\n\n指定日期范围过滤:"
            if start_date:
                task += f"\n- 开始日期: {start_date}"
            if end_date:
                task += f"\n- 结束日期: {end_date}"
        
        task += f"\n\n请获取最多 {max_results} 条新闻。"
        task += "\n返回的结果应包括：新闻标题、发布日期、来源、链接和摘要。"
        
        return await self._run_agent(task)
    
    async def search_stock_news(
        self,
        symbol: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Search for stock-related news.
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
            start_date: Start date in YYYY-MM-DD format (optional)
            end_date: End date in YYYY-MM-DD format (optional)
            max_results: Maximum number of results to retrieve
        
        Returns:
            Dictionary containing stock news results
        """
        task = f"搜索关于股票 {symbol} 的新闻和相关信息"
        
        if start_date or end_date:
            task += "\n\n使用Google搜索语法指定日期范围:"
            if start_date and end_date:
                task += f"\n搜索范围: after:{start_date} before:{end_date}"
            elif start_date:
                task += f"\n搜索范围: after:{start_date}"
            elif end_date:
                task += f"\n搜索范围: before:{end_date}"
        
        task += f"\n\n请获取最多 {max_results} 条相关新闻。"
        task += "\n返回的结果应包括：新闻标题、发布日期、内容摘要、来源链接。"
        
        return await self._run_agent(task)
    
    async def _run_agent(self, task: str) -> Dict[str, Any]:
        """
        Run the browser use agent with the given task.
        
        Args:
            task: The task for the agent to perform
        
        Returns:
            Dictionary containing results and metadata
        """
        try:
            agent = Agent(task=task, llm=self.llm)
            
            # Run the agent with timeout
            result = await asyncio.wait_for(agent.run(), timeout=self.timeout)
            
            return {
                "status": "success",
                "task": task,
                "result": result,
                "timestamp": datetime.now().isoformat(),
                "error": None
            }
        except asyncio.TimeoutError:
            return {
                "status": "timeout",
                "task": task,
                "result": None,
                "timestamp": datetime.now().isoformat(),
                "error": f"Agent execution exceeded timeout of {self.timeout} seconds"
            }
        except Exception as e:
            return {
                "status": "error",
                "task": task,
                "result": None,
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }


async def search_google(
    query: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    ollama_host: str = "localhost:11434",
    ollama_model: str = "qwen2:latest",
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Convenience function for Google search with browser automation.
    
    Args:
        query: Search query
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
        ollama_host: Ollama server host and port
        ollama_model: Ollama model name
        max_results: Maximum number of results
    
    Returns:
        Dictionary containing search results
    """
    agent = BrowserSearchAgent(
        ollama_host=ollama_host,
        ollama_model=ollama_model
    )
    return await agent.search_google(
        query=query,
        start_date=start_date,
        end_date=end_date,
        max_results=max_results
    )


async def search_stock_news(
    symbol: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    ollama_host: str = "localhost:11434",
    ollama_model: str = "qwen2:latest",
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Convenience function for stock news search.
    
    Args:
        symbol: Stock ticker symbol
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
        ollama_host: Ollama server host and port
        ollama_model: Ollama model name
        max_results: Maximum number of results
    
    Returns:
        Dictionary containing news results
    """
    agent = BrowserSearchAgent(
        ollama_host=ollama_host,
        ollama_model=ollama_model
    )
    return await agent.search_stock_news(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        max_results=max_results
    )


if __name__ == "__main__":
    # Example usage
    load_dotenv()
    
    async def example():
        # Example 1: Google search with date range
        print("=" * 80)
        print("Example 1: Google Search for TSLA in June 2024")
        print("=" * 80)
        
        result = await search_google(
            query="TSLA stock",
            start_date="2024-06-01",
            end_date="2024-06-30",
            ollama_host="localhost:11434",
            ollama_model="qwen2:latest",
            max_results=5
        )
        print(f"Status: {result['status']}")
        print(f"Timestamp: {result['timestamp']}")
        if result['error']:
            print(f"Error: {result['error']}")
        else:
            print(f"Result:\n{result['result']}")
        
        # Example 2: Stock news search
        print("\n" + "=" * 80)
        print("Example 2: Stock News Search")
        print("=" * 80)
        
        result = await search_stock_news(
            symbol="AAPL",
            start_date="2024-01-01",
            end_date="2024-01-31",
            ollama_host="localhost:11434",
            ollama_model="qwen2:latest",
            max_results=5
        )
        print(f"Status: {result['status']}")
        print(f"Timestamp: {result['timestamp']}")
        if result['error']:
            print(f"Error: {result['error']}")
        else:
            print(f"Result:\n{result['result']}")
    
    asyncio.run(example())
