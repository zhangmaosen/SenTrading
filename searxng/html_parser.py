"""
Searxng HTML 结果解析器

从 Searxng 返回的 HTML 中提取搜索结果。
"""

import re
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from html import unescape

logger = logging.getLogger(__name__)


class HTMLResultParser:
    """解析 Searxng HTML 搜索结果"""
    
    @staticmethod
    def parse_results(html: str) -> List[Dict[str, Any]]:
        """
        从 HTML 中解析搜索结果
        
        参数:
            html: Searxng 返回的 HTML 文本
        
        返回:
            搜索结果列表，每项包含: title, url, content, engine, publish_date
        """
        results = []
        
        # 使用正则表达式提取 article 标签
        articles = re.findall(
            r'<article[^>]*class="[^"]*result[^"]*"[^>]*>(.*?)</article>',
            html,
            re.DOTALL
        )
        
        logger.debug(f"找到 {len(articles)} 个搜索结果")
        
        for article_html in articles:
            result = HTMLResultParser._parse_article(article_html)
            if result:
                results.append(result)
        
        return results
    
    @staticmethod
    def _parse_article(article_html: str) -> Optional[Dict[str, Any]]:
        """
        解析单个 article 标签
        
        参数:
            article_html: article 标签的内容
        
        返回:
            解析后的结果字典，或 None 如果解析失败
        """
        try:
            # 提取标题和链接
            # <h3><a href="URL" rel="noreferrer">标题</a></h3>
            title_match = re.search(
                r'<h3>\s*<a[^>]*href="([^"]*)"[^>]*>([^<]*)</a>',
                article_html
            )
            if not title_match:
                return None
            
            url = unescape(title_match.group(1))
            title = unescape(title_match.group(2)).strip()
            
            # 提取内容/摘要
            # <p class="content">内容</p>
            content_match = re.search(
                r'<p\s+class="content">([^<]*(?:<[^>]*>[^<]*)*)</p>',
                article_html
            )
            content = ""
            if content_match:
                content_html = content_match.group(1)
                # 移除 HTML 标签
                content = re.sub(r'<[^>]*>', '', content_html)
                content = unescape(content).strip()
                # 清理多余空格
                content = re.sub(r'\s+', ' ', content)
            
            # 提取发布日期（如果有）
            # 通常在内容中，格式如 "2023年11月16日 - "
            publish_date = None
            date_match = re.search(r'(\d{4}年\d{1,2}月\d{1,2}日)', content)
            if date_match:
                publish_date = date_match.group(1)
            
            # 提取搜索引擎
            # <span>引擎名</span>
            engines_match = re.findall(
                r'<div\s+class="engines">(.*?)</div>',
                article_html,
                re.DOTALL
            )
            engine = "unknown"
            if engines_match:
                engine_html = engines_match[0]
                engine_match = re.search(r'<span>([^<]*)</span>', engine_html)
                if engine_match:
                    engine = engine_match.group(1).strip()
            
            return {
                "title": title,
                "url": url,
                "content": content,
                "engine": engine,
                "publish_date": publish_date,
            }
        
        except Exception as e:
            logger.warning(f"解析 article 失败: {e}")
            return None
    
    @staticmethod
    def parse_stats(html: str) -> Dict[str, Any]:
        """
        从 HTML 中提取统计信息
        
        参数:
            html: Searxng 返回的 HTML 文本
        
        返回:
            包含统计信息的字典
        """
        stats = {
            "total_results": None,
            "execution_time": None,
        }
        
        # 查找结果数量统计，通常在页面底部
        # 格式如 "About 1,234,567 results (0.23 seconds)"
        stats_match = re.search(
            r'About[\s\S]*?(\d+(?:,\d{3})*)\s+results?\s+\(([0-9.]+)\s+seconds?\)',
            html
        )
        if stats_match:
            # 移除逗号
            total = stats_match.group(1).replace(',', '')
            stats["total_results"] = int(total)
            stats["execution_time"] = float(stats_match.group(2))
        
        return stats


def extract_search_results(html: str) -> Dict[str, Any]:
    """
    便利函数：从 HTML 中提取所有搜索结果和统计信息
    
    参数:
        html: Searxng 返回的 HTML 文本
    
    返回:
        包含 results 和 stats 的字典
    """
    return {
        "results": HTMLResultParser.parse_results(html),
        "stats": HTMLResultParser.parse_stats(html),
    }
