<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { User, Lock, Message, UserFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 当前模式：login / register
const mode = ref('login')

// 表单数据
const loginForm = reactive({
    username: '',
    password: ''
})

const registerForm = reactive({
    username: '',
    password: '',
    confirmPassword: '',
    nickname: '',
    email: ''
})

// 加载状态
const loading = ref(false)

// 表单引用
const loginFormRef = ref(null)
const registerFormRef = ref(null)

// 登录表单验证规则
const loginRules = {
    username: [
        { required: true, message: '请输入用户名', trigger: 'blur' }
    ],
    password: [
        { required: true, message: '请输入密码', trigger: 'blur' }
    ]
}

// 注册表单验证规则
const registerRules = {
    username: [
        { required: true, message: '请输入用户名', trigger: 'blur' },
        { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
    ],
    password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
    ],
    confirmPassword: [
        { required: true, message: '请确认密码', trigger: 'blur' },
        {
            validator: (rule, value, callback) => {
                if (value !== registerForm.password) {
                    callback(new Error('两次输入密码不一致'))
                } else {
                    callback()
                }
            },
            trigger: 'blur'
        }
    ],
    email: [
        { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
    ]
}

// 切换模式
function switchMode(newMode) {
    mode.value = newMode
}

// 登录
async function handleLogin() {
    const valid = await loginFormRef.value?.validate().catch(() => false)
    if (!valid) return

    loading.value = true
    try {
        await authStore.login(loginForm.username, loginForm.password)
        ElMessage.success('登录成功')
        
        // 跳转到之前的页面或首页
        const redirect = route.query.redirect || '/apps'
        router.push(redirect)
    } catch (e) {
        ElMessage.error(e.message || '登录失败')
    } finally {
        loading.value = false
    }
}

// 注册
async function handleRegister() {
    const valid = await registerFormRef.value?.validate().catch(() => false)
    if (!valid) return

    loading.value = true
    try {
        await authStore.register(
            registerForm.username,
            registerForm.password,
            registerForm.nickname,
            registerForm.email
        )
        ElMessage.success('注册成功')
        
        // 跳转到之前的页面或首页
        const redirect = route.query.redirect || '/apps'
        router.push(redirect)
    } catch (e) {
        ElMessage.error(e.message || '注册失败')
    } finally {
        loading.value = false
    }
}
</script>

<template>
    <div class="min-h-dvh flex items-center justify-center bg-gradient-to-br from-blue-50 via-white to-purple-50 p-4">
        <div class="w-full max-w-md">
            <!-- Logo 和标题 -->
            <div class="text-center mb-8">
                <div class="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 text-white text-2xl font-bold mb-4 shadow-lg">
                    AI
                </div>
                <h1 class="text-2xl font-bold text-slate-800">智能体应用市场</h1>
                <p class="text-slate-500 mt-2">{{ mode === 'login' ? '登录您的账户' : '创建新账户' }}</p>
            </div>

            <!-- 表单卡片 -->
            <div class="bg-white rounded-2xl shadow-xl p-8 border border-slate-100">
                <!-- Tab 切换 -->
                <div class="flex mb-6 bg-slate-100 rounded-lg p-1">
                    <button 
                        @click="switchMode('login')"
                        :class="[
                            'flex-1 py-2 rounded-md text-sm font-medium transition-all',
                            mode === 'login' 
                                ? 'bg-white text-slate-800 shadow-sm' 
                                : 'text-slate-500 hover:text-slate-700'
                        ]"
                    >
                        登录
                    </button>
                    <button 
                        @click="switchMode('register')"
                        :class="[
                            'flex-1 py-2 rounded-md text-sm font-medium transition-all',
                            mode === 'register' 
                                ? 'bg-white text-slate-800 shadow-sm' 
                                : 'text-slate-500 hover:text-slate-700'
                        ]"
                    >
                        注册
                    </button>
                </div>

                <!-- 登录表单 -->
                <el-form 
                    v-if="mode === 'login'"
                    ref="loginFormRef"
                    :model="loginForm"
                    :rules="loginRules"
                    @submit.prevent="handleLogin"
                >
                    <el-form-item prop="username">
                        <el-input 
                            v-model="loginForm.username" 
                            placeholder="用户名"
                            size="large"
                            :prefix-icon="User"
                        />
                    </el-form-item>
                    <el-form-item prop="password">
                        <el-input 
                            v-model="loginForm.password" 
                            type="password"
                            placeholder="密码"
                            size="large"
                            :prefix-icon="Lock"
                            show-password
                            @keyup.enter="handleLogin"
                        />
                    </el-form-item>
                    <el-form-item>
                        <el-button 
                            type="primary" 
                            size="large" 
                            class="w-full"
                            :loading="loading"
                            @click="handleLogin"
                        >
                            登录
                        </el-button>
                    </el-form-item>
                </el-form>

                <!-- 注册表单 -->
                <el-form 
                    v-else
                    ref="registerFormRef"
                    :model="registerForm"
                    :rules="registerRules"
                    @submit.prevent="handleRegister"
                >
                    <el-form-item prop="username">
                        <el-input 
                            v-model="registerForm.username" 
                            placeholder="用户名 (3-20个字符)"
                            size="large"
                            :prefix-icon="User"
                        />
                    </el-form-item>
                    <el-form-item prop="password">
                        <el-input 
                            v-model="registerForm.password" 
                            type="password"
                            placeholder="密码 (至少6个字符)"
                            size="large"
                            :prefix-icon="Lock"
                            show-password
                        />
                    </el-form-item>
                    <el-form-item prop="confirmPassword">
                        <el-input 
                            v-model="registerForm.confirmPassword" 
                            type="password"
                            placeholder="确认密码"
                            size="large"
                            :prefix-icon="Lock"
                            show-password
                        />
                    </el-form-item>
                    <el-form-item prop="nickname">
                        <el-input 
                            v-model="registerForm.nickname" 
                            placeholder="昵称 (可选)"
                            size="large"
                            :prefix-icon="UserFilled"
                        />
                    </el-form-item>
                    <el-form-item prop="email">
                        <el-input 
                            v-model="registerForm.email" 
                            placeholder="邮箱 (可选)"
                            size="large"
                            :prefix-icon="Message"
                        />
                    </el-form-item>
                    <el-form-item>
                        <el-button 
                            type="primary" 
                            size="large" 
                            class="w-full"
                            :loading="loading"
                            @click="handleRegister"
                        >
                            注册
                        </el-button>
                    </el-form-item>
                </el-form>

                <!-- 测试账号提示 -->
                <div class="mt-4 p-3 bg-blue-50 rounded-lg text-sm text-blue-700">
                    <p class="font-medium mb-1">测试账号</p>
                    <p>用户名: <code class="bg-blue-100 px-1 rounded">admin</code> 密码: <code class="bg-blue-100 px-1 rounded">123456</code></p>
                </div>
            </div>

            <!-- 底部信息 -->
            <p class="text-center text-slate-400 text-sm mt-6">
                © 2024 智能体应用市场. All rights reserved.
            </p>
        </div>
    </div>
</template>

<style scoped>
:deep(.el-input__wrapper) {
    border-radius: 8px;
}
</style>
