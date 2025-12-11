<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppCard from '@/components/AppCard.vue'
import { getApps, createApp, updateApp, deleteApp } from '@/data/getApps'
import { useAuthStore } from '@/stores/auth'
import { User, SwitchButton, Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

const list = ref([])
const loading = ref(false)
const error = ref('')

// 对话框相关
const dialogVisible = ref(false)
const dialogMode = ref('create') // 'create' | 'edit'
const dialogLoading = ref(false)
const currentApp = ref({
  id: null,
  name: '',
  description: '',
  avatar: ''
})

// 加载智能体列表
async function loadApps() {
  loading.value = true
  error.value = ''
  try {
    list.value = await getApps()
  } catch (e) {
    error.value = e?.message || '加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  // 检查是否已登录
  if (!authStore.isLoggedIn) {
    router.push('/login')
    return
  }
  loadApps()
})

// 登出
function handleLogout() {
  authStore.logout()
  router.push('/login')
}

// 跳转登录
function goLogin() {
  router.push('/login')
}

// 打开新建对话框
function openCreateDialog() {
  dialogMode.value = 'create'
  currentApp.value = {
    id: null,
    name: '',
    description: '',
    avatar: ''
  }
  dialogVisible.value = true
}

// 打开编辑对话框
function openEditDialog(item) {
  dialogMode.value = 'edit'
  currentApp.value = {
    id: item.id,
    name: item.name,
    description: item.description || '',
    avatar: item.avatar || ''
  }
  dialogVisible.value = true
}

// 提交表单
async function handleSubmit() {
  if (!currentApp.value.name.trim()) {
    ElMessage.warning('请输入智能体名称')
    return
  }

  dialogLoading.value = true
  try {
    if (dialogMode.value === 'create') {
      await createApp({
        name: currentApp.value.name,
        description: currentApp.value.description,
        avatar: currentApp.value.avatar || undefined
      })
      ElMessage.success('创建成功')
    } else {
      await updateApp(currentApp.value.id, {
        name: currentApp.value.name,
        description: currentApp.value.description,
        avatar: currentApp.value.avatar || undefined
      })
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    await loadApps()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    dialogLoading.value = false
  }
}

// 删除智能体
async function handleDelete(item) {
  try {
    await ElMessageBox.confirm(
      `确定要删除智能体「${item.name}」吗？此操作不可恢复。`,
      '删除确认',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    )
    
    await deleteApp(item.id)
    ElMessage.success('删除成功')
    await loadApps()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}
</script>

<template>
  <section class="min-h-dvh bg-slate-50 text-slate-800 antialiased">
    <!-- 顶部导航栏 -->
    <header class="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
      <div class="mx-auto max-w-screen-xl px-4 py-3 flex items-center justify-between">
        <div class="flex items-center gap-2">
          <div class="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 text-white text-sm font-bold flex items-center justify-center">
            AI
          </div>
          <span class="font-semibold text-slate-800">我的智能体</span>
        </div>
        
        <!-- 用户信息 -->
        <div class="flex items-center gap-3">
          <template v-if="authStore.isLoggedIn">
            <el-dropdown trigger="click">
              <div class="flex items-center gap-2 cursor-pointer hover:bg-slate-100 rounded-lg px-3 py-1.5 transition">
                <el-avatar :size="32" :src="authStore.avatar">
                  <el-icon><User /></el-icon>
                </el-avatar>
                <span class="text-sm font-medium text-slate-700">{{ authStore.nickname }}</span>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item disabled>
                    <span class="text-slate-500">{{ authStore.username }}</span>
                  </el-dropdown-item>
                  <el-dropdown-item divided @click="handleLogout">
                    <el-icon><SwitchButton /></el-icon>
                    <span>退出登录</span>
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" @click="goLogin">登录</el-button>
          </template>
        </div>
      </div>
    </header>

    <div class="mx-auto max-w-screen-xl px-4 py-6 space-y-5">
      <header class="flex items-center justify-between">
        <div class="space-y-1">
          <h2 class="text-lg font-medium text-slate-900">智能体列表</h2>
          <p class="text-sm text-slate-500">管理您的 AI 智能体，支持新建、编辑和删除。</p>
        </div>
        <el-button type="primary" :icon="Plus" @click="openCreateDialog">
          新建智能体
        </el-button>
      </header>

      <!-- 加载态 -->
      <el-skeleton v-if="loading" animated :count="6">
        <template #template>
          <div class="grid gap-5 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
            <div class="rounded-2xl border border-slate-200 bg-white p-5">
              <el-skeleton-item variant="image" style="width:56px;height:56px;border-radius:12px" />
              <el-skeleton-item variant="h1" style="width:60%;margin-top:12px" />
              <el-skeleton-item variant="text" />
              <el-skeleton-item variant="text" style="width:80%" />
            </div>
          </div>
        </template>
      </el-skeleton>

      <!-- 错误态 -->
      <el-alert v-else-if="error" type="error" :title="error" show-icon />

      <!-- 空态 -->
      <el-empty v-else-if="!list.length" description="暂无智能体">
        <el-button type="primary" @click="openCreateDialog">创建第一个智能体</el-button>
      </el-empty>

      <!-- 数据态 -->
      <div v-else class="grid gap-5 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
        <AppCard 
          v-for="item in list" 
          :key="item.id" 
          :item="item" 
          @edit="openEditDialog"
          @delete="handleDelete"
        />
      </div>
    </div>

    <!-- 新建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '新建智能体' : '编辑智能体'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="currentApp" label-width="80px">
        <el-form-item label="名称" required>
          <el-input 
            v-model="currentApp.name" 
            placeholder="请输入智能体名称"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="描述">
          <el-input 
            v-model="currentApp.description" 
            type="textarea" 
            :rows="4"
            placeholder="请输入智能体描述"
            maxlength="2000"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="图标URL">
          <el-input 
            v-model="currentApp.avatar" 
            placeholder="留空将自动生成图标"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="dialogLoading" @click="handleSubmit">
          {{ dialogMode === 'create' ? '创建' : '保存' }}
        </el-button>
      </template>
    </el-dialog>
  </section>
</template>
