"""
数据存储模块 - 将搜索结果保存到文件

支持多种格式：JSON、CSV、Markdown 等
"""

import json
import csv
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class DataStorageManager:
    """数据存储管理器"""
    
    def __init__(self, output_dir: str = "output"):
        """
        初始化存储管理器
        
        参数:
            output_dir: 输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        logger.info(f"初始化存储管理器，输出目录: {self.output_dir}")
    
    def save_json(self, data: List[Dict[str, Any]], filename: str = None) -> Path:
        """
        保存为 JSON 文件
        
        参数:
            data: 数据列表
            filename: 文件名，默认为 results_[timestamp].json
        
        返回:
            保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{timestamp}.json"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"保存 JSON 文件: {filepath} ({len(data)} 条记录)")
        return filepath
    
    def save_csv(self, data: List[Dict[str, Any]], filename: str = None, 
                 fields: List[str] = None) -> Path:
        """
        保存为 CSV 文件
        
        参数:
            data: 数据列表
            filename: 文件名，默认为 results_[timestamp].csv
            fields: CSV 列名，默认使用数据中的所有键
        
        返回:
            保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{timestamp}.csv"
        
        if not data:
            logger.warning("没有数据要保存")
            return None
        
        # 自动检测字段
        if not fields:
            fields = list(data[0].keys())
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            
            for row in data:
                # 只保存指定的字段，其他置为空
                clean_row = {k: row.get(k, '') for k in fields}
                writer.writerow(clean_row)
        
        logger.info(f"保存 CSV 文件: {filepath} ({len(data)} 条记录)")
        return filepath
    
    def save_markdown(self, data: List[Dict[str, Any]], filename: str = None,
                      query: str = None) -> Path:
        """
        保存为 Markdown 文件
        
        参数:
            data: 数据列表
            filename: 文件名，默认为 results_[timestamp].md
            query: 搜索关键词，用于生成标题
        
        返回:
            保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{timestamp}.md"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # 标题
            if query:
                f.write(f"# 搜索结果: {query}\n\n")
            else:
                f.write("# 搜索结果\n\n")
            
            # 统计信息
            f.write(f"**总计:** {len(data)} 条结果\n")
            f.write(f"**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 结果详情
            f.write("---\n\n")
            
            for i, item in enumerate(data, 1):
                f.write(f"## [{i}] {item.get('title', '无标题')}\n\n")
                
                # URL
                if item.get('url'):
                    f.write(f"**链接:** [{item['url']}]({item['url']})\n\n")
                
                # 元数据
                f.write("**元数据:**\n")
                if item.get('engine'):
                    f.write(f"- 引擎: `{item['engine']}`\n")
                if item.get('publish_date'):
                    f.write(f"- 发布时间: {item['publish_date']}\n")
                f.write("\n")
                
                # 摘要
                if item.get('content'):
                    f.write("**摘要:**\n\n")
                    f.write(f"{item['content']}\n\n")
                
                # 页面内容
                if item.get('page_content'):
                    f.write("**页面内容:**\n\n")
                    f.write(f"{item['page_content']}\n\n")
                
                f.write("---\n\n")
        
        logger.info(f"保存 Markdown 文件: {filepath} ({len(data)} 条记录)")
        return filepath
    
    def save_txt(self, data: List[Dict[str, Any]], filename: str = None,
                 query: str = None) -> Path:
        """
        保存为纯文本文件
        
        参数:
            data: 数据列表
            filename: 文件名，默认为 results_[timestamp].txt
            query: 搜索关键词
        
        返回:
            保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{timestamp}.txt"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # 标题
            if query:
                f.write(f"搜索结果: {query}\n")
            else:
                f.write("搜索结果\n")
            
            f.write("=" * 80 + "\n\n")
            
            # 统计
            f.write(f"总计: {len(data)} 条结果\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 结果
            for i, item in enumerate(data, 1):
                f.write(f"\n[{i}] {item.get('title', '无标题')}\n")
                f.write("-" * 80 + "\n")
                
                if item.get('url'):
                    f.write(f"URL: {item['url']}\n")
                
                if item.get('engine'):
                    f.write(f"引擎: {item['engine']}\n")
                
                if item.get('publish_date'):
                    f.write(f"发布时间: {item['publish_date']}\n")
                
                if item.get('content'):
                    f.write(f"\n摘要:\n{item['content']}\n")
                
                if item.get('page_content'):
                    content_preview = item['page_content'][:300]
                    f.write(f"\n页面内容 (前 300 字):\n{content_preview}...\n")
                
                f.write("\n")
        
        logger.info(f"保存文本文件: {filepath} ({len(data)} 条记录)")
        return filepath
    
    def save_all_formats(self, data: List[Dict[str, Any]], query: str = None,
                        basename: str = None) -> Dict[str, Path]:
        """
        一次保存所有格式
        
        参数:
            data: 数据列表
            query: 搜索关键词
            basename: 文件名前缀，默认使用时间戳
        
        返回:
            {格式: 路径} 字典
        """
        if not basename:
            basename = datetime.now().strftime("results_%Y%m%d_%H%M%S")
        
        results = {}
        
        results['json'] = self.save_json(data, f"{basename}.json")
        results['csv'] = self.save_csv(data, f"{basename}.csv")
        results['markdown'] = self.save_markdown(data, f"{basename}.md", query)
        results['txt'] = self.save_txt(data, f"{basename}.txt", query)
        
        logger.info(f"已保存所有格式: {basename}")
        return results
    
    def list_files(self) -> List[Path]:
        """列出输出目录中的所有文件"""
        files = sorted(self.output_dir.glob("*"), key=lambda x: x.stat().st_mtime, reverse=True)
        return files


def save_results(data: List[Dict[str, Any]], query: str = None, 
                output_dir: str = "output", format: str = "json") -> Path:
    """
    便利函数：快速保存结果
    
    参数:
        data: 搜索结果数据
        query: 搜索关键词
        output_dir: 输出目录
        format: 保存格式 (json/csv/markdown/txt/all)
    
    返回:
        保存的文件路径
    """
    manager = DataStorageManager(output_dir)
    
    if format == "json":
        return manager.save_json(data)
    elif format == "csv":
        return manager.save_csv(data)
    elif format == "markdown":
        return manager.save_markdown(data, query=query)
    elif format == "txt":
        return manager.save_txt(data, query=query)
    elif format == "all":
        results = manager.save_all_formats(data, query=query)
        return results
    else:
        raise ValueError(f"不支持的格式: {format}")
