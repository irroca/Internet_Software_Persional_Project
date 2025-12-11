/**
 * AI 服务 API
 * 与 Python FastAPI 后端交互
 */

// AI服务基础URL
// 开发环境直接访问 AI 服务，生产环境通过 Nginx 代理
const AI_BASE_URL = import.meta.env.VITE_AI_API_URL || ''

// 创建专门用于AI服务的axios实例
import axios from 'axios'

const aiHttp = axios.create({
  baseURL: AI_BASE_URL,
  timeout: 60000, // AI请求可能较慢,设置60秒超时
})

// 请求拦截器 - 添加JWT Token
aiHttp.interceptors.request.use(config => {
  // 直接从 localStorage 获取 token，避免 Pinia 初始化问题
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器
aiHttp.interceptors.response.use(
  response => {
    const data = response.data
    if (data.code === 200) {
      return data.data
    }
    return Promise.reject(new Error(data.message || '请求失败'))
  },
  error => {
    if (error.response?.status === 401) {
      // 清除本地存储并跳转登录
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error.response?.data || error)
  }
)

// ==================== 智能体配置 ====================

/**
 * 获取智能体配置
 */
export async function getAppConfig(appId) {
  return aiHttp.get(`/api/ai/apps/${appId}/config`)
}

/**
 * 更新智能体配置
 */
export async function updateAppConfig(appId, config) {
  return aiHttp.put(`/api/ai/apps/${appId}/config`, config)
}

/**
 * 获取支持的模型列表
 */
export async function getSupportedModels() {
  return aiHttp.get('/api/ai/models')
}

// ==================== 会话管理 ====================

/**
 * 获取智能体的会话列表
 */
export async function getSessions(appId) {
  return aiHttp.get(`/api/ai/apps/${appId}/sessions`)
}

/**
 * 创建新会话
 */
export async function createSession(appId) {
  return aiHttp.post(`/api/ai/apps/${appId}/sessions`)
}

/**
 * 删除会话
 */
export async function deleteSession(sessionId) {
  return aiHttp.delete(`/api/ai/sessions/${sessionId}`)
}

/**
 * 更新会话标题
 */
export async function updateSessionTitle(sessionId, title) {
  return aiHttp.put(`/api/ai/sessions/${sessionId}/title`, null, { params: { title } })
}

// ==================== 消息 ====================

/**
 * 获取会话消息历史
 */
export async function getMessages(sessionId) {
  return aiHttp.get(`/api/ai/sessions/${sessionId}/messages`)
}

// ==================== 聊天 ====================

/**
 * 发送聊天消息 (非流式)
 */
export async function sendMessage(appId, message, sessionId = null) {
  return aiHttp.post('/api/ai/chat', {
    app_id: appId,
    session_id: sessionId,
    message: message
  })
}

/**
 * 流式聊天
 * @param {number} appId - 智能体ID
 * @param {string} message - 用户消息
 * @param {number|null} sessionId - 会话ID
 * @param {function} onMessage - 收到消息回调 (content) => void
 * @param {function} onDone - 完成回调 (fullContent, tokens, sessionId) => void
 * @param {function} onError - 错误回调 (error) => void
 */
export function sendMessageStream(appId, message, sessionId, onMessage, onDone, onError) {
  // 直接从 localStorage 获取 token
  const token = localStorage.getItem('token')
  
  fetch(`${AI_BASE_URL}/api/ai/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
      app_id: appId,
      session_id: sessionId,
      message: message
    })
  })
  .then(response => {
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`)
    }
    
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    let currentSessionId = sessionId
    
    function read() {
      reader.read().then(({ done, value }) => {
        if (done) {
          return
        }
        
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() // 保留不完整的行
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              
              if (data.type === 'session') {
                currentSessionId = data.sessionId
              } else if (data.type === 'content') {
                onMessage && onMessage(data.content)
              } else if (data.type === 'done') {
                onDone && onDone(data.full_content, data.total_tokens, currentSessionId)
              } else if (data.type === 'error') {
                onError && onError(new Error(data.error))
              }
            } catch (e) {
              // 忽略解析错误
            }
          }
        }
        
        read()
      }).catch(err => {
        onError && onError(err)
      })
    }
    
    read()
  })
  .catch(err => {
    onError && onError(err)
  })
}
