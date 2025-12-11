"""
AI Service - 配置模块
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # 阿里云百炼 API
    DASHSCOPE_API_KEY: str = os.getenv("DASHSCOPE_API_KEY", "")
    DASHSCOPE_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    # 数据库配置
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_NAME: str = os.getenv("DB_NAME", "demo_db")
    DB_USER: str = os.getenv("DB_USER", "demo")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "demo123")
    
    # JWT配置
    JWT_SECRET: str = os.getenv("JWT_SECRET", "your-super-secret-key-for-jwt-authentication-2024")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS384")
    
    # 服务配置
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8001"))
    
    # 支持的模型列表
    SUPPORTED_MODELS: list = [
        "qwen-turbo",
        "qwen-plus", 
        "qwen-max",
        "qwen-max-longcontext",
        "qwen-vl-plus",
        "qwen-vl-max"
    ]


settings = Settings()
