"""
Simple LLM Provider for Meta-Cognitive Agent System
支持 OpenAI 和 Ollama
"""

import os
import sys
import requests
import json
from typing import Dict, List, Optional, Literal

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

try:
    from config import get_ollama_config
    OLLAMA_CONFIG = get_ollama_config()
except ImportError:
    OLLAMA_CONFIG = {
        "host": "http://100.103.46.96:11434",
        "model": "qwen3:30b"
    }


class SimpleLLMProvider:
    """
    LLM 提供者（支持 OpenAI 和 Ollama）
    """
    
    def __init__(
        self,
        provider: Literal["openai", "ollama"] = "ollama",
        api_key: Optional[str] = None,
        ollama_base_url: Optional[str] = None
    ):
        """
        初始化 LLM 提供者
        
        Args:
            provider: 提供者类型 ("openai" 或 "ollama")
            api_key: OpenAI API key，如果为 None 则从环境变量读取
            ollama_base_url: Ollama 服务器地址，如果为 None 则从 config.py 读取
        """
        self.provider = provider
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.ollama_base_url = ollama_base_url or OLLAMA_CONFIG.get("host", "http://100.103.46.96:11434")
        self.client = None
        
        if provider == "openai" and self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            except ImportError:
                print("⚠️ OpenAI 未安装，请运行: pip install openai")
        elif provider == "ollama":
            # 测试 Ollama 连接
            try:
                response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=2)
                if response.status_code == 200:
                    models = response.json().get('models', [])
                    model_names = [m.get('name', '') for m in models]
                    print(f"✓ 已连接到 Ollama 服务器: {self.ollama_base_url}")
                    print(f"  可用模型: {', '.join(model_names[:5])}")
                else:
                    print(f"⚠️ Ollama 服务器响应异常: {response.status_code}")
            except Exception as e:
                print(f"⚠️ 无法连接到 Ollama ({self.ollama_base_url}): {e}")
                print(f"   请确保 Ollama 正在运行或检查网络连接")
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "qwen3:30b",
        temperature: float = 0.7,
        max_tokens: int = 12800
    ) -> Dict:
        """
        调用 LLM 完成对话
        
        Args:
            messages: 消息列表 [{"role": "system", "content": "..."}, ...]
            model: 模型名称 (Ollama: "qwen3:30b", OpenAI: "gpt-4o-mini")
            temperature: 生成温度
            max_tokens: 最大 token 数
        
        Returns:
            {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "响应内容"
                        }
                    }
                ]
            }
        """
        if self.provider == "ollama":
            return self._call_ollama(messages, model, temperature, max_tokens)
        elif self.provider == "openai":
            return self._call_openai(messages, model, temperature, max_tokens)
        else:
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "⚠️ 未知的 LLM 提供者"
                        }
                    }
                ]
            }
    
    def _call_ollama(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int
    ) -> Dict:
        """调用 Ollama API"""
        try:
            # Ollama chat API
            url = f"{self.ollama_base_url}/api/chat"
            
            payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(url, json=payload, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                
                # 转换为统一格式
                return {
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": result.get("message", {}).get("content", "")
                            }
                        }
                    ]
                }
            else:
                error_msg = f"Ollama API 错误: {response.status_code}"
                print(f"⚠️ {error_msg}")
                return {
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": error_msg
                            }
                        }
                    ]
                }
        except Exception as e:
            error_msg = f"Ollama 调用失败: {str(e)}"
            print(f"⚠️ {error_msg}")
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": error_msg
                        }
                    }
                ]
            }
    
    def _call_openai(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int
    ) -> Dict:
        """调用 OpenAI API"""
        if not self.client:
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "⚠️ OpenAI 未配置，请设置 OPENAI_API_KEY"
                        }
                    }
                ]
            }
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 转换为字典格式
            return {
                "choices": [
                    {
                        "message": {
                            "role": choice.message.role,
                            "content": choice.message.content
                        }
                    }
                    for choice in response.choices
                ]
            }
        except Exception as e:
            error_msg = f"OpenAI 调用失败: {str(e)}"
            print(f"⚠️ {error_msg}")
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": error_msg
                        }
                    }
                ]
            }


# 全局单例
_llm_provider = None


def get_llm_provider(
    provider: Literal["openai", "ollama"] = "ollama",
    **kwargs
) -> SimpleLLMProvider:
    """
    获取全局 LLM 提供者单例
    
    Args:
        provider: "openai" 或 "ollama"
        **kwargs: 传递给 SimpleLLMProvider 的其他参数
    """
    global _llm_provider
    if _llm_provider is None:
        _llm_provider = SimpleLLMProvider(provider=provider, **kwargs)
    return _llm_provider


def reset_llm_provider():
    """重置 LLM 提供者（用于切换提供者）"""
    global _llm_provider
    _llm_provider = None
