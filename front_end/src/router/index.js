import { createRouter, createWebHistory } from 'vue-router'

const Apps = () => import('@/views/AppsView.vue')
const Login = () => import('@/views/LoginView.vue')
const Chat = () => import('@/views/ChatView.vue')

const router = createRouter({
    history: createWebHistory(),
    routes: [
        { path: '/', redirect: '/apps' },
        { path: '/apps', name: 'apps', component: Apps, meta: { requiresAuth: true } },
        { path: '/chat/:id', name: 'chat', component: Chat, meta: { requiresAuth: true } },
        { path: '/login', name: 'login', component: Login, meta: { guest: true } },
    ],
})

// 路由守卫
router.beforeEach((to, from, next) => {
    const token = localStorage.getItem('token')
    const isLoggedIn = !!token
    
    // 如果是访客页面（登录页），已登录用户跳转到首页
    if (to.meta.guest && isLoggedIn) {
        next('/apps')
        return
    }
    
    // 需要登录的页面，未登录用户跳转到登录页
    if (to.meta.requiresAuth && !isLoggedIn) {
        next('/login')
        return
    }
    
    // 其他情况正常访问
    next()
})

export default router
