import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, register as registerApi, getCurrentUser } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
    // 状态
    const token = ref(localStorage.getItem('token') || '')
    const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

    // 计算属性
    const isLoggedIn = computed(() => !!token.value)
    const username = computed(() => user.value?.username || '')
    const nickname = computed(() => user.value?.nickname || user.value?.username || '')
    const avatar = computed(() => user.value?.avatar || '')

    // 登录
    async function login(usernameInput, password) {
        const data = await loginApi(usernameInput, password)
        setAuth(data.token, data.user)
        return data
    }

    // 注册
    async function register(usernameInput, password, nickname, email) {
        const data = await registerApi(usernameInput, password, nickname, email)
        setAuth(data.token, data.user)
        return data
    }

    // 设置认证信息
    function setAuth(tokenValue, userValue) {
        token.value = tokenValue
        user.value = userValue
        localStorage.setItem('token', tokenValue)
        localStorage.setItem('user', JSON.stringify(userValue))
    }

    // 登出
    function logout() {
        token.value = ''
        user.value = null
        localStorage.removeItem('token')
        localStorage.removeItem('user')
    }

    // 刷新用户信息
    async function refreshUser() {
        if (!token.value) return
        try {
            const userData = await getCurrentUser()
            user.value = userData
            localStorage.setItem('user', JSON.stringify(userData))
        } catch (e) {
            // Token 无效，清除登录状态
            logout()
        }
    }

    // 检查登录状态
    async function checkAuth() {
        if (token.value) {
            await refreshUser()
        }
    }

    return {
        token,
        user,
        isLoggedIn,
        username,
        nickname,
        avatar,
        login,
        register,
        logout,
        refreshUser,
        checkAuth
    }
})
