"""
AI Service - 数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AppConfig(BaseModel):
    """智能体配置"""
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    avatar: Optional[str] = None
    system_prompt: Optional[str] = Field(None, alias="systemPrompt")
    model: str = "qwen-plus"
    temperature: float = 0.7
    max_tokens: int = Field(2000, alias="maxTokens")
    top_p: float = Field(0.8, alias="topP")
    top_k: int = Field(50, alias="topK")
    
    class Config:
        populate_by_name = True  # 允许同时使用别名和原字段名


class AppConfigUpdate(BaseModel):
    """更新智能体配置"""
    system_prompt: Optional[str] = Field(None, alias="systemPrompt")
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0, le=2)
    max_tokens: Optional[int] = Field(None, ge=1, le=8000, alias="maxTokens")
    top_p: Optional[float] = Field(None, ge=0, le=1, alias="topP")
    top_k: Optional[int] = Field(None, ge=1, le=100, alias="topK")
    
    class Config:
        populate_by_name = True  # 允许同时使用别名和原字段名


class ChatMessage(BaseModel):
    """聊天消息"""
    role: str  # user, assistant, system
    content: str


class ChatRequest(BaseModel):
    """聊天请求"""
    app_id: int
    session_id: Optional[int] = None
    message: str


class ChatSession(BaseModel):
    """聊天会话"""
    id: int
    user_id: int
    app_id: int
    title: str
    created_at: datetime
    updated_at: datetime


class ChatMessageRecord(BaseModel):
    """聊天消息记录"""
    id: int
    session_id: int
    role: str
    content: str
    tokens: int = 0
    created_at: datetime


class ApiResponse(BaseModel):
    """统一API响应"""
    code: int = 200
    message: str = "success"
    data: Optional[dict | list] = None
