"""
网页内容爬虫 - 获取搜索结果链接的正文内容

从搜索结果的 URL 中获取页面的主要文本内容。
"""

import logging
import requests
from typing import Optional, Dict, Any
from html.parser import HTMLParser
from urllib.parse import urljoin
import time

logger = logging.getLogger(__name__)


class ContentExtractor(HTMLParser):
    """从 HTML 中提取正文内容"""
    
    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.skip_tags = {'script', 'style', 'meta', 'link', 'noscript'}
        self.current_tag = None
        self.in_skip_tag = False
    
    def handle_starttag(self, tag, attrs):
        if tag in self.skip_tags:
            self.in_skip_tag = True
        self.current_tag = tag
    
    def handle_endtag(self, tag):
        if tag in self.skip_tags:
            self.in_skip_tag = False
        self.current_tag = None
    
    def handle_data(self, data):
        if not self.in_skip_tag and data.strip():
            self.text_parts.append(data.strip())
    
    def get_text(self) -> str:
        """获取提取的文本"""
        # 用空格连接文本部分，然后清理多余空格
        text = ' '.join(self.text_parts)
        # 清理多余空格和换行
        text = ' '.join(text.split())
        return text


class WebContentCrawler:
    """网页内容爬虫"""
    
    def __init__(self, timeout: int = 10, max_length: int = 5000):
        """
        初始化爬虫
        
        参数:
            timeout: 请求超时时间（秒）
            max_length: 最大提取内容长度
        """
        self.timeout = timeout
        self.max_length = max_length
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
    
    def get_content(self, url: str) -> Optional[str]:
        """
        获取网页正文内容
        
        参数:
            url: 网页 URL
        
        返回:
            提取的正文内容，或 None 如果获取失败
        """
        try:
            logger.debug(f"获取内容: {url}")
            
            response = self.session.get(url, timeout=self.timeout, verify=False)
            response.raise_for_status()
            response.encoding = response.apparent_encoding or 'utf-8'
            
            # 提取文本内容
            extractor = ContentExtractor()
            extractor.feed(response.text)
            content = extractor.get_text()
            
            # 限制长度
            if len(content) > self.max_length:
                content = content[:self.max_length] + "..."
            
            logger.debug(f"成功获取内容，长度: {len(content)} 字符")
            return content
        
        except requests.exceptions.Timeout:
            logger.warning(f"获取超时: {url}")
            return None
        
        except requests.exceptions.ConnectionError:
            logger.warning(f"连接失败: {url}")
            return None
        
        except requests.exceptions.HTTPError as e:
            logger.warning(f"HTTP 错误 {e.response.status_code}: {url}")
            return None
        
        except Exception as e:
            logger.warning(f"获取内容失败: {url} - {e}")
            return None
    
    def get_contents_batch(self, urls: list, delay: float = 0.5) -> Dict[str, Optional[str]]:
        """
        批量获取多个 URL 的内容
        
        参数:
            urls: URL 列表
            delay: 请求间隔（秒），避免过快请求
        
        返回:
            {url: content} 字典
        """
        results = {}
        
        for i, url in enumerate(urls, 1):
            logger.info(f"处理 {i}/{len(urls)}: {url[:50]}...")
            
            content = self.get_content(url)
            results[url] = content
            
            # 延迟避免被封
            if i < len(urls):
                time.sleep(delay)
        
        return results
    
    def close(self):
        """关闭会话"""
        if self.session:
            self.session.close()


def enrich_search_results(results: list, crawl: bool = True, delay: float = 1.0) -> list:
    """
    为搜索结果添加网页内容
    
    参数:
        results: 搜索结果列表（来自 HTMLResultParser.parse_results）
        crawl: 是否爬取内容
        delay: 请求间隔（秒）
    
    返回:
        增强后的结果列表，每个结果添加 'page_content' 字段
    """
    if not crawl:
        return results
    
    # 提取所有 URL
    urls = [r["url"] for r in results]
    
    # 批量获取内容
    crawler = WebContentCrawler()
    try:
        contents = crawler.get_contents_batch(urls, delay=delay)
    finally:
        crawler.close()
    
    # 将内容添加到结果中
    for result in results:
        result["page_content"] = contents.get(result["url"])
    
    return results
