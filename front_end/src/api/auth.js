import { http } from '@/utils/http'

/**
 * 用户登录
 */
export async function login(username, password) {
    const data = await http.post('/v1/auth/login', { username, password })
    return data
}

/**
 * 用户注册
 */
export async function register(username, password, nickname, email) {
    const data = await http.post('/v1/auth/register', { 
        username, 
        password, 
        nickname: nickname || undefined,
        email: email || undefined 
    })
    return data
}

/**
 * 获取当前用户信息
 */
export async function getCurrentUser() {
    const data = await http.get('/v1/auth/me')
    return data
}
