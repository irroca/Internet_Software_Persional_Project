<script setup>
import { ref, onMounted, watch, nextTick, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { 
  getAppConfig, updateAppConfig, getSupportedModels,
  getSessions, createSession, deleteSession,
  getMessages, sendMessageStream 
} from '@/data/aiService'
import { 
  ArrowLeft, Setting, ChatDotRound, Plus, Delete,
  Position, User, SwitchButton
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// 智能体ID
const appId = computed(() => Number(route.params.id))

// ==================== 状态 ====================
const loading = ref(true)
const appConfig = ref(null)
const supportedModels = ref([])

// 会话相关
const sessions = ref([])
const currentSessionId = ref(null)
const messages = ref([])
const messagesLoading = ref(false)

// 输入相关
const userInput = ref('')
const sending = ref(false)
const streamingContent = ref('')

// 配置面板
const configPanelVisible = ref(true)
const configForm = ref({
  systemPrompt: '',
  model: 'qwen-plus',
  temperature: 0.7,
  maxTokens: 2000,
  topP: 0.8,
  topK: 50
})

// 消息列表引用
const messagesContainer = ref(null)

// ==================== 生命周期 ====================
onMounted(async () => {
  if (!authStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  await Promise.all([
    loadAppConfig(),
    loadModels(),
    loadSessions()
  ])
  loading.value = false
})

// 监听会话切换
watch(currentSessionId, async (newId) => {
  if (newId) {
    await loadMessages(newId)
  } else {
    messages.value = []
  }
})

// ==================== 数据加载 ====================
async function loadAppConfig() {
  try {
    const data = await getAppConfig(appId.value)
    appConfig.value = data
    
    // 同步到配置表单
    configForm.value = {
      systemPrompt: data.systemPrompt || '',
      model: data.model || 'qwen-plus',
      temperature: data.temperature || 0.7,
      maxTokens: data.maxTokens || 2000,
      topP: data.topP || 0.8,
      topK: data.topK || 50
    }
  } catch (e) {
    ElMessage.error('加载智能体配置失败')
    router.push('/')
  }
}

async function loadModels() {
  try {
    supportedModels.value = await getSupportedModels()
  } catch (e) {
    console.error('加载模型列表失败', e)
  }
}

async function loadSessions() {
  try {
    sessions.value = await getSessions(appId.value)
    // 自动选择最新会话
    if (sessions.value.length > 0 && !currentSessionId.value) {
      currentSessionId.value = sessions.value[0].id
    }
  } catch (e) {
    console.error('加载会话列表失败', e)
  }
}

async function loadMessages(sessionId) {
  messagesLoading.value = true
  try {
    messages.value = await getMessages(sessionId)
    scrollToBottom()
  } catch (e) {
    console.error('加载消息失败', e)
  } finally {
    messagesLoading.value = false
  }
}

// ==================== 配置操作 ====================
async function saveConfig() {
  try {
    await updateAppConfig(appId.value, {
      systemPrompt: configForm.value.systemPrompt,
      model: configForm.value.model,
      temperature: configForm.value.temperature,
      maxTokens: configForm.value.maxTokens,
      topP: configForm.value.topP,
      topK: configForm.value.topK
    })
    ElMessage.success('配置已保存')
    await loadAppConfig()
  } catch (e) {
    ElMessage.error('保存配置失败')
  }
}

// ==================== 会话操作 ====================
async function handleCreateSession() {
  try {
    const session = await createSession(appId.value)
    await loadSessions()
    currentSessionId.value = session.id
    ElMessage.success('已创建新会话')
  } catch (e) {
    ElMessage.error('创建会话失败')
  }
}

async function handleDeleteSession(sessionId) {
  try {
    await ElMessageBox.confirm('确定要删除这个会话吗？', '删除确认', {
      type: 'warning'
    })
    
    await deleteSession(sessionId)
    await loadSessions()
    
    if (currentSessionId.value === sessionId) {
      currentSessionId.value = sessions.value[0]?.id || null
    }
    
    ElMessage.success('会话已删除')
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

function selectSession(sessionId) {
  currentSessionId.value = sessionId
}

// ==================== 聊天操作 ====================
async function handleSend() {
  const content = userInput.value.trim()
  if (!content || sending.value) return
  
  sending.value = true
  userInput.value = ''
  streamingContent.value = ''
  
  // 添加用户消息到列表
  messages.value.push({
    id: Date.now(),
    role: 'user',
    content: content,
    createdAt: new Date().toISOString()
  })
  
  scrollToBottom()
  
  // 添加一个占位的助手消息
  const assistantMsgId = Date.now() + 1
  messages.value.push({
    id: assistantMsgId,
    role: 'assistant',
    content: '',
    streaming: true,
    createdAt: new Date().toISOString()
  })
  
  sendMessageStream(
    appId.value,
    content,
    currentSessionId.value,
    // onMessage
    (chunk) => {
      const msg = messages.value.find(m => m.id === assistantMsgId)
      if (msg) {
        msg.content += chunk
        scrollToBottom()
      }
    },
    // onDone
    async (fullContent, tokens, newSessionId) => {
      const msg = messages.value.find(m => m.id === assistantMsgId)
      if (msg) {
        msg.streaming = false
        msg.tokens = tokens
      }
      
      // 如果是新会话，更新会话ID并刷新列表
      if (newSessionId && newSessionId !== currentSessionId.value) {
        currentSessionId.value = newSessionId
        await loadSessions()
      }
      
      sending.value = false
    },
    // onError
    (error) => {
      const msg = messages.value.find(m => m.id === assistantMsgId)
      if (msg) {
        msg.content = `错误: ${error.message || '请求失败'}`
        msg.streaming = false
        msg.error = true
      }
      sending.value = false
      ElMessage.error('发送失败: ' + (error.message || '未知错误'))
    }
  )
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSend()
  }
}

// ==================== 导航 ====================
function goBack() {
  router.push('/')
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <div class="h-screen flex flex-col bg-slate-100">
    <!-- 顶部导航 -->
    <header class="h-14 bg-white border-b border-slate-200 flex items-center justify-between px-4 shrink-0">
      <div class="flex items-center gap-3">
        <el-button text @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          <span class="ml-1">返回</span>
        </el-button>
        <div class="w-px h-5 bg-slate-200"></div>
        <div class="flex items-center gap-2" v-if="appConfig">
          <img :src="appConfig.avatar" class="w-8 h-8 rounded-lg" alt="">
          <span class="font-medium text-slate-800">{{ appConfig.name }}</span>
        </div>
      </div>
      
      <div class="flex items-center gap-3">
        <el-button text @click="configPanelVisible = !configPanelVisible">
          <el-icon><Setting /></el-icon>
          <span class="ml-1">{{ configPanelVisible ? '隐藏配置' : '显示配置' }}</span>
        </el-button>
        
        <el-dropdown trigger="click">
          <div class="flex items-center gap-2 cursor-pointer hover:bg-slate-100 rounded-lg px-3 py-1.5">
            <el-avatar :size="28" :src="authStore.avatar">
              <el-icon><User /></el-icon>
            </el-avatar>
            <span class="text-sm text-slate-700">{{ authStore.nickname }}</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="handleLogout">
                <el-icon><SwitchButton /></el-icon>
                <span>退出登录</span>
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>
    
    <!-- 主体内容 -->
    <div class="flex-1 flex overflow-hidden" v-loading="loading">
      <!-- 左侧: 人设提示词 -->
      <div v-show="configPanelVisible" class="w-80 bg-white border-r border-slate-200 flex flex-col shrink-0">
        <div class="p-4 border-b border-slate-200">
          <h3 class="font-medium text-slate-800 flex items-center gap-2">
            <el-icon><ChatDotRound /></el-icon>
            人设与提示词
          </h3>
        </div>
        <div class="flex-1 p-4 overflow-auto">
          <el-input
            v-model="configForm.systemPrompt"
            type="textarea"
            :rows="12"
            placeholder="设置智能体的人设和回复逻辑，例如：你是一个专业的编程助手，擅长解答技术问题..."
            resize="none"
          />
          <p class="text-xs text-slate-400 mt-2">
            系统提示词将作为每次对话的上下文，指导智能体的行为方式
          </p>
        </div>
      </div>
      
      <!-- 中间: 编排设置 -->
      <div v-show="configPanelVisible" class="w-72 bg-slate-50 border-r border-slate-200 flex flex-col shrink-0">
        <div class="p-4 border-b border-slate-200">
          <h3 class="font-medium text-slate-800 flex items-center gap-2">
            <el-icon><Setting /></el-icon>
            模型编排
          </h3>
        </div>
        <div class="flex-1 p-4 overflow-auto space-y-4">
          <!-- 基座模型 -->
          <div>
            <label class="text-sm text-slate-600 mb-1.5 block">基座模型</label>
            <el-select v-model="configForm.model" class="w-full">
              <el-option 
                v-for="m in supportedModels" 
                :key="m.id" 
                :label="m.name" 
                :value="m.id"
              >
                <div>
                  <div>{{ m.name }}</div>
                  <div class="text-xs text-slate-400">{{ m.description }}</div>
                </div>
              </el-option>
            </el-select>
          </div>
          
          <!-- Temperature -->
          <div>
            <label class="text-sm text-slate-600 mb-1.5 flex items-center justify-between">
              <span>Temperature</span>
              <span class="text-blue-500">{{ configForm.temperature }}</span>
            </label>
            <el-slider v-model="configForm.temperature" :min="0" :max="2" :step="0.1" />
            <p class="text-xs text-slate-400">控制输出的随机性，值越高越有创意</p>
          </div>
          
          <!-- Max Tokens -->
          <div>
            <label class="text-sm text-slate-600 mb-1.5 flex items-center justify-between">
              <span>Max Tokens</span>
              <span class="text-blue-500">{{ configForm.maxTokens }}</span>
            </label>
            <el-slider v-model="configForm.maxTokens" :min="100" :max="8000" :step="100" />
            <p class="text-xs text-slate-400">限制回复的最大长度</p>
          </div>
          
          <!-- Top P -->
          <div>
            <label class="text-sm text-slate-600 mb-1.5 flex items-center justify-between">
              <span>Top P</span>
              <span class="text-blue-500">{{ configForm.topP }}</span>
            </label>
            <el-slider v-model="configForm.topP" :min="0" :max="1" :step="0.05" />
            <p class="text-xs text-slate-400">核采样概率阈值</p>
          </div>
          
          <!-- Top K -->
          <div>
            <label class="text-sm text-slate-600 mb-1.5 flex items-center justify-between">
              <span>Top K</span>
              <span class="text-blue-500">{{ configForm.topK }}</span>
            </label>
            <el-slider v-model="configForm.topK" :min="1" :max="100" :step="1" />
            <p class="text-xs text-slate-400">采样候选Token数量</p>
          </div>
          
          <el-button type="primary" class="w-full" @click="saveConfig">
            保存配置
          </el-button>
        </div>
      </div>
      
      <!-- 右侧: 聊天区域 -->
      <div class="flex-1 flex overflow-hidden">
        <!-- 会话列表 -->
        <div class="w-56 bg-white border-r border-slate-200 flex flex-col shrink-0">
          <div class="p-3 border-b border-slate-200 flex items-center justify-between">
            <span class="text-sm font-medium text-slate-600">会话列表</span>
            <el-button type="primary" size="small" :icon="Plus" @click="handleCreateSession">
              新建
            </el-button>
          </div>
          <div class="flex-1 overflow-auto">
            <div v-if="sessions.length === 0" class="p-4 text-center text-sm text-slate-400">
              暂无会话，点击新建开始
            </div>
            <div 
              v-for="session in sessions"
              :key="session.id"
              class="p-3 border-b border-slate-100 cursor-pointer hover:bg-slate-50 transition group"
              :class="{ 'bg-blue-50': currentSessionId === session.id }"
              @click="selectSession(session.id)"
            >
              <div class="flex items-center justify-between">
                <span class="text-sm text-slate-700 truncate flex-1">{{ session.title }}</span>
                <el-button 
                  text 
                  size="small" 
                  class="opacity-0 group-hover:opacity-100"
                  @click.stop="handleDeleteSession(session.id)"
                >
                  <el-icon class="text-slate-400 hover:text-red-500"><Delete /></el-icon>
                </el-button>
              </div>
              <div class="text-xs text-slate-400 mt-1">
                {{ new Date(session.updatedAt).toLocaleString() }}
              </div>
            </div>
          </div>
        </div>
        
        <!-- 聊天主区域 -->
        <div class="flex-1 flex flex-col bg-slate-50">
          <!-- 消息列表 -->
          <div ref="messagesContainer" class="flex-1 overflow-auto p-4 space-y-4" v-loading="messagesLoading">
            <div v-if="!currentSessionId" class="h-full flex items-center justify-center">
              <div class="text-center text-slate-400">
                <el-icon class="text-4xl mb-2"><ChatDotRound /></el-icon>
                <p>选择或创建会话开始聊天</p>
              </div>
            </div>
            
            <template v-else>
              <div v-if="messages.length === 0 && !messagesLoading" class="h-full flex items-center justify-center">
                <div class="text-center text-slate-400">
                  <el-icon class="text-4xl mb-2"><ChatDotRound /></el-icon>
                  <p>开始和智能体对话吧</p>
                </div>
              </div>
              
              <div 
                v-for="msg in messages" 
                :key="msg.id"
                class="flex gap-3"
                :class="{ 'flex-row-reverse': msg.role === 'user' }"
              >
                <!-- 头像 -->
                <div class="shrink-0">
                  <div 
                    v-if="msg.role === 'user'"
                    class="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center text-white text-sm"
                  >
                    {{ authStore.nickname?.charAt(0) || 'U' }}
                  </div>
                  <img 
                    v-else
                    :src="appConfig?.avatar" 
                    class="w-8 h-8 rounded-full"
                    alt=""
                  >
                </div>
                
                <!-- 消息内容 -->
                <div 
                  class="max-w-[70%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed"
                  :class="{
                    'bg-blue-500 text-white': msg.role === 'user',
                    'bg-white text-slate-700 shadow-sm': msg.role === 'assistant',
                    'border border-red-200 bg-red-50': msg.error
                  }"
                >
                  <div class="whitespace-pre-wrap break-words">{{ msg.content }}</div>
                  <div v-if="msg.streaming" class="mt-1">
                    <span class="inline-block w-2 h-4 bg-slate-400 animate-pulse"></span>
                  </div>
                  <div v-if="msg.tokens && !msg.streaming" class="text-xs opacity-60 mt-1">
                    Token: {{ msg.tokens }}
                  </div>
                </div>
              </div>
            </template>
          </div>
          
          <!-- 输入区域 -->
          <div class="p-4 bg-white border-t border-slate-200">
            <div class="flex gap-3">
              <el-input
                v-model="userInput"
                type="textarea"
                :rows="2"
                :disabled="!currentSessionId || sending"
                placeholder="输入消息，按 Enter 发送，Shift+Enter 换行"
                resize="none"
                @keydown="handleKeydown"
              />
              <el-button 
                type="primary" 
                :icon="Position"
                :loading="sending"
                :disabled="!currentSessionId || !userInput.trim()"
                @click="handleSend"
              >
                发送
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* 自定义滚动条 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}
</style>
