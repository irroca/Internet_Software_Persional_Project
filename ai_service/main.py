"""
AI Service - FastAPI 主应用
智能体聊天服务，集成 Qwen 大模型 API
"""
import json
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

from config import settings
from database import get_db_cursor
from auth import get_current_user_id
from models import (
    AppConfig, AppConfigUpdate, ChatRequest, 
    ChatSession, ChatMessageRecord, ApiResponse
)
from qwen_service import qwen_service

app = FastAPI(
    title="AI Service",
    description="智能体聊天服务 - 集成 Qwen 大模型",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 智能体配置接口 ====================

@app.get("/api/ai/apps/{app_id}/config")
async def get_app_config(
    app_id: int,
    user_id: int = Depends(get_current_user_id)
):
    """获取智能体配置"""
    with get_db_cursor() as cursor:
        cursor.execute(
            """SELECT id, user_id, name, description, avatar, 
                      system_prompt, model, temperature, max_tokens, top_p, top_k
               FROM t_app WHERE id = %s AND user_id = %s""",
            (app_id, user_id)
        )
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="智能体不存在")
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "id": row["id"],
                "userId": row["user_id"],
                "name": row["name"],
                "description": row["description"],
                "avatar": row["avatar"],
                "systemPrompt": row["system_prompt"],
                "model": row["model"],
                "temperature": float(row["temperature"]) if row["temperature"] else 0.7,
                "maxTokens": row["max_tokens"],
                "topP": float(row["top_p"]) if row["top_p"] else 0.8,
                "topK": row["top_k"]
            }
        }


@app.put("/api/ai/apps/{app_id}/config")
async def update_app_config(
    app_id: int,
    config: AppConfigUpdate,
    user_id: int = Depends(get_current_user_id)
):
    """更新智能体配置"""
    with get_db_cursor() as cursor:
        # 检查权限
        cursor.execute(
            "SELECT id FROM t_app WHERE id = %s AND user_id = %s",
            (app_id, user_id)
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="智能体不存在")
        
        # 构建更新语句
        updates = []
        values = []
        
        if config.system_prompt is not None:
            updates.append("system_prompt = %s")
            values.append(config.system_prompt)
        if config.model is not None:
            updates.append("model = %s")
            values.append(config.model)
        if config.temperature is not None:
            updates.append("temperature = %s")
            values.append(config.temperature)
        if config.max_tokens is not None:
            updates.append("max_tokens = %s")
            values.append(config.max_tokens)
        if config.top_p is not None:
            updates.append("top_p = %s")
            values.append(config.top_p)
        if config.top_k is not None:
            updates.append("top_k = %s")
            values.append(config.top_k)
        
        if updates:
            updates.append("updated_at = NOW()")
            values.append(app_id)
            
            cursor.execute(
                f"UPDATE t_app SET {', '.join(updates)} WHERE id = %s",
                values
            )
        
        return {"code": 200, "message": "配置已更新"}


@app.get("/api/ai/models")
async def get_supported_models():
    """获取支持的模型列表"""
    models = [
        {"id": "qwen-turbo", "name": "Qwen Turbo", "description": "速度快，适合简单任务"},
        {"id": "qwen-plus", "name": "Qwen Plus", "description": "均衡型，推荐使用"},
        {"id": "qwen-max", "name": "Qwen Max", "description": "效果最好，适合复杂任务"},
        {"id": "qwen-max-longcontext", "name": "Qwen Max 长文本", "description": "支持超长上下文"},
    ]
    return {"code": 200, "message": "success", "data": models}


# ==================== 会话管理接口 ====================

@app.get("/api/ai/apps/{app_id}/sessions")
async def get_sessions(
    app_id: int,
    user_id: int = Depends(get_current_user_id)
):
    """获取智能体的会话列表"""
    with get_db_cursor() as cursor:
        cursor.execute(
            """SELECT id, title, created_at, updated_at 
               FROM t_chat_session 
               WHERE app_id = %s AND user_id = %s 
               ORDER BY updated_at DESC""",
            (app_id, user_id)
        )
        rows = cursor.fetchall()
        
        sessions = [{
            "id": row["id"],
            "title": row["title"],
            "createdAt": row["created_at"].isoformat() if row["created_at"] else None,
            "updatedAt": row["updated_at"].isoformat() if row["updated_at"] else None
        } for row in rows]
        
        return {"code": 200, "message": "success", "data": sessions}


@app.post("/api/ai/apps/{app_id}/sessions")
async def create_session(
    app_id: int,
    user_id: int = Depends(get_current_user_id)
):
    """创建新会话"""
    with get_db_cursor() as cursor:
        # 检查智能体是否存在
        cursor.execute(
            "SELECT id FROM t_app WHERE id = %s AND user_id = %s",
            (app_id, user_id)
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="智能体不存在")
        
        cursor.execute(
            """INSERT INTO t_chat_session (user_id, app_id, title) 
               VALUES (%s, %s, %s)""",
            (user_id, app_id, "新会话")
        )
        session_id = cursor.lastrowid
        
        return {
            "code": 200, 
            "message": "success", 
            "data": {"id": session_id, "title": "新会话"}
        }


@app.delete("/api/ai/sessions/{session_id}")
async def delete_session(
    session_id: int,
    user_id: int = Depends(get_current_user_id)
):
    """删除会话"""
    with get_db_cursor() as cursor:
        cursor.execute(
            "DELETE FROM t_chat_session WHERE id = %s AND user_id = %s",
            (session_id, user_id)
        )
        return {"code": 200, "message": "会话已删除"}


@app.put("/api/ai/sessions/{session_id}/title")
async def update_session_title(
    session_id: int,
    title: str,
    user_id: int = Depends(get_current_user_id)
):
    """更新会话标题"""
    with get_db_cursor() as cursor:
        cursor.execute(
            """UPDATE t_chat_session SET title = %s, updated_at = NOW() 
               WHERE id = %s AND user_id = %s""",
            (title, session_id, user_id)
        )
        return {"code": 200, "message": "标题已更新"}


# ==================== 消息接口 ====================

@app.get("/api/ai/sessions/{session_id}/messages")
async def get_messages(
    session_id: int,
    user_id: int = Depends(get_current_user_id)
):
    """获取会话消息历史"""
    with get_db_cursor() as cursor:
        # 验证会话所有权
        cursor.execute(
            "SELECT id FROM t_chat_session WHERE id = %s AND user_id = %s",
            (session_id, user_id)
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="会话不存在")
        
        cursor.execute(
            """SELECT id, role, content, tokens, created_at 
               FROM t_chat_message 
               WHERE session_id = %s 
               ORDER BY created_at ASC""",
            (session_id,)
        )
        rows = cursor.fetchall()
        
        messages = [{
            "id": row["id"],
            "role": row["role"],
            "content": row["content"],
            "tokens": row["tokens"],
            "createdAt": row["created_at"].isoformat() if row["created_at"] else None
        } for row in rows]
        
        return {"code": 200, "message": "success", "data": messages}


# ==================== 聊天接口 ====================

@app.post("/api/ai/chat")
async def chat(
    request: ChatRequest,
    user_id: int = Depends(get_current_user_id)
):
    """非流式聊天接口"""
    with get_db_cursor() as cursor:
        # 获取智能体配置
        cursor.execute(
            """SELECT id, system_prompt, model, temperature, max_tokens, top_p, top_k
               FROM t_app WHERE id = %s AND user_id = %s""",
            (request.app_id, user_id)
        )
        app_config = cursor.fetchone()
        
        if not app_config:
            raise HTTPException(status_code=404, detail="智能体不存在")
        
        # 获取或创建会话
        session_id = request.session_id
        if not session_id:
            cursor.execute(
                """INSERT INTO t_chat_session (user_id, app_id, title) 
                   VALUES (%s, %s, %s)""",
                (user_id, request.app_id, request.message[:20] + "...")
            )
            session_id = cursor.lastrowid
        
        # 获取历史消息
        cursor.execute(
            """SELECT role, content FROM t_chat_message 
               WHERE session_id = %s ORDER BY created_at ASC LIMIT 20""",
            (session_id,)
        )
        history = cursor.fetchall()
        
        # 构建消息列表
        messages = []
        if app_config["system_prompt"]:
            messages.append({"role": "system", "content": app_config["system_prompt"]})
        
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        messages.append({"role": "user", "content": request.message})
        
        # 保存用户消息
        cursor.execute(
            """INSERT INTO t_chat_message (session_id, role, content) 
               VALUES (%s, %s, %s)""",
            (session_id, "user", request.message)
        )
        
        # 调用 Qwen API
        result = qwen_service.chat(
            messages=messages,
            model=app_config["model"] or "qwen-plus",
            temperature=float(app_config["temperature"]) if app_config["temperature"] else 0.7,
            max_tokens=app_config["max_tokens"] or 2000,
            top_p=float(app_config["top_p"]) if app_config["top_p"] else 0.8,
            top_k=app_config["top_k"] or 50
        )
        
        # 保存助手回复
        cursor.execute(
            """INSERT INTO t_chat_message (session_id, role, content, tokens) 
               VALUES (%s, %s, %s, %s)""",
            (session_id, "assistant", result["content"], result["tokens"])
        )
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "sessionId": session_id,
                "content": result["content"],
                "tokens": result["tokens"]
            }
        }


@app.post("/api/ai/chat/stream")
async def chat_stream(
    request: ChatRequest,
    user_id: int = Depends(get_current_user_id)
):
    """流式聊天接口 (SSE)"""
    
    # 获取配置和历史
    with get_db_cursor() as cursor:
        # 获取智能体配置
        cursor.execute(
            """SELECT id, system_prompt, model, temperature, max_tokens, top_p, top_k
               FROM t_app WHERE id = %s AND user_id = %s""",
            (request.app_id, user_id)
        )
        app_config = cursor.fetchone()
        
        if not app_config:
            raise HTTPException(status_code=404, detail="智能体不存在")
        
        # 获取或创建会话
        session_id = request.session_id
        if not session_id:
            cursor.execute(
                """INSERT INTO t_chat_session (user_id, app_id, title) 
                   VALUES (%s, %s, %s)""",
                (user_id, request.app_id, request.message[:20] + "..." if len(request.message) > 20 else request.message)
            )
            session_id = cursor.lastrowid
        
        # 获取历史消息
        cursor.execute(
            """SELECT role, content FROM t_chat_message 
               WHERE session_id = %s ORDER BY created_at ASC LIMIT 20""",
            (session_id,)
        )
        history = cursor.fetchall()
        
        # 构建消息列表
        messages = []
        if app_config["system_prompt"]:
            messages.append({"role": "system", "content": app_config["system_prompt"]})
        
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        messages.append({"role": "user", "content": request.message})
        
        # 保存用户消息
        cursor.execute(
            """INSERT INTO t_chat_message (session_id, role, content) 
               VALUES (%s, %s, %s)""",
            (session_id, "user", request.message)
        )
        user_message_id = cursor.lastrowid
    
    # 定义流式生成器
    async def generate():
        full_content = ""
        total_tokens = 0
        
        # 先发送session_id
        yield f"data: {json.dumps({'type': 'session', 'sessionId': session_id}, ensure_ascii=False)}\n\n"
        
        try:
            for chunk in qwen_service.chat_stream(
                messages=messages,
                model=app_config["model"] or "qwen-plus",
                temperature=float(app_config["temperature"]) if app_config["temperature"] else 0.7,
                max_tokens=app_config["max_tokens"] or 2000,
                top_p=float(app_config["top_p"]) if app_config["top_p"] else 0.8,
                top_k=app_config["top_k"] or 50
            ):
                yield chunk
                
                # 解析chunk获取完整内容
                if chunk.startswith("data: "):
                    try:
                        data = json.loads(chunk[6:].strip())
                        if data.get("type") == "done":
                            full_content = data.get("full_content", "")
                            total_tokens = data.get("total_tokens", 0)
                    except:
                        pass
            
            # 保存助手回复
            if full_content:
                with get_db_cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO t_chat_message (session_id, role, content, tokens) 
                           VALUES (%s, %s, %s, %s)""",
                        (session_id, "assistant", full_content, total_tokens)
                    )
                    
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)}, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# ==================== 健康检查 ====================

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "ai-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
