"""
AI Service - JWT认证模块
"""
from jose import JWTError, jwt
from fastapi import HTTPException, Header
from typing import Optional
from config import settings


def verify_token(authorization: Optional[str] = Header(None, alias="Authorization")) -> dict:
    """验证JWT Token并返回用户信息"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format")
    
    token = authorization[7:]  # 去掉 "Bearer " 前缀
    
    try:
        payload = jwt.decode(
            token, 
            settings.JWT_SECRET, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        user_id = payload.get("userId")
        username = payload.get("sub")
        
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token payload: missing userId")
        
        return {
            "user_id": user_id,
            "username": username
        }
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Token validation failed: {str(e)}")


def get_current_user_id(authorization: Optional[str] = Header(None, alias="Authorization")) -> int:
    """获取当前登录用户ID"""
    user = verify_token(authorization)
    return user["user_id"]
