"""
AI Service - Qwen API 调用服务
"""
import json
from typing import Generator, Optional, List
from openai import OpenAI
from config import settings
from models import ChatMessage


class QwenService:
    """Qwen API 服务"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.DASHSCOPE_API_KEY,
            base_url=settings.DASHSCOPE_BASE_URL
        )
    
    def chat_stream(
        self,
        messages: List[dict],
        model: str = "qwen-plus",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        top_p: float = 0.8,
        top_k: int = 50
    ) -> Generator[str, None, None]:
        """
        流式聊天接口
        
        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            model: 模型名称
            temperature: 采样温度
            max_tokens: 最大输出token数
            top_p: 核采样概率
            top_k: 采样候选数
            
        Yields:
            SSE格式的流式响应
        """
        try:
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=top_p,
                # top_k=top_k,  # 注意：OpenAI兼容接口可能不支持top_k
                stream=True,
                stream_options={"include_usage": True}
            )
            
            total_tokens = 0
            full_content = ""
            
            for chunk in completion:
                chunk_data = chunk.model_dump()
                
                # 提取内容
                if chunk_data.get("choices"):
                    delta = chunk_data["choices"][0].get("delta", {})
                    content = delta.get("content", "")
                    if content:
                        full_content += content
                        yield f"data: {json.dumps({'type': 'content', 'content': content}, ensure_ascii=False)}\n\n"
                
                # 提取使用量信息
                if chunk_data.get("usage"):
                    usage = chunk_data["usage"]
                    total_tokens = usage.get("total_tokens", 0)
            
            # 发送完成信号
            yield f"data: {json.dumps({'type': 'done', 'total_tokens': total_tokens, 'full_content': full_content}, ensure_ascii=False)}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)}, ensure_ascii=False)}\n\n"
    
    def chat(
        self,
        messages: List[dict],
        model: str = "qwen-plus",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        top_p: float = 0.8,
        top_k: int = 50
    ) -> dict:
        """
        非流式聊天接口
        
        Returns:
            {"content": "...", "tokens": 123}
        """
        try:
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=top_p,
                stream=False
            )
            
            content = completion.choices[0].message.content
            total_tokens = completion.usage.total_tokens if completion.usage else 0
            
            return {
                "content": content,
                "tokens": total_tokens
            }
        except Exception as e:
            raise Exception(f"Qwen API 调用失败: {str(e)}")


# 全局服务实例
qwen_service = QwenService()
