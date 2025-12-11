import { http } from '@/utils/http'

/**
 * 获取当前用户的智能体列表
 */
export async function getApps() {
    const list = await http.get('/apps')
    return Array.isArray(list) ? list : []
}

/**
 * 获取单个智能体详情
 */
export async function getAppById(id) {
    return await http.get(`/apps/${id}`)
}

/**
 * 创建智能体
 */
export async function createApp(data) {
    return await http.post('/apps', data)
}

/**
 * 更新智能体
 */
export async function updateApp(id, data) {
    return await http.put(`/apps/${id}`, data)
}

/**
 * 删除智能体
 */
export async function deleteApp(id) {
    return await http.delete(`/apps/${id}`)
}
