<script setup>
import { useRouter } from 'vue-router'
import { Edit, Delete, ChatDotRound } from '@element-plus/icons-vue'

const router = useRouter()

const props = defineProps({ 
  item: { type: Object, required: true }
})

const emit = defineEmits(['edit', 'delete'])

function handleClick() {
  router.push(`/chat/${props.item.id}`)
}

function handleEdit() {
  emit('edit', props.item)
}

function handleDelete() {
  emit('delete', props.item)
}
</script>

<template>
  <article
      class="group rounded-2xl border border-slate-200 bg-white p-5 shadow-[0_1px_0_rgba(0,0,0,0.02)]
           hover:shadow-md hover:-translate-y-0.5 transition-all duration-200 cursor-pointer"
      @click="handleClick"
  >
    <div class="flex items-start gap-4">
      <img :src="item.avatar" :alt="item.name" loading="lazy"
           class="size-14 rounded-xl object-cover ring-1 ring-slate-100 flex-shrink-0" />

      <div class="min-w-0 flex-1">
        <div class="flex items-center justify-between gap-2">
          <h3 class="font-semibold truncate text-slate-900">{{ item.name }}</h3>
          <!-- 操作按钮 -->
          <div class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
            <el-tooltip content="进入聊天" placement="top">
              <el-button 
                type="success" 
                :icon="ChatDotRound" 
                size="small" 
                circle 
                @click.stop="handleClick"
              />
            </el-tooltip>
            <el-tooltip content="编辑" placement="top">
              <el-button 
                type="primary" 
                :icon="Edit" 
                size="small" 
                circle 
                @click.stop="handleEdit"
              />
            </el-tooltip>
            <el-tooltip content="删除" placement="top">
              <el-button 
                type="danger" 
                :icon="Delete" 
                size="small" 
                circle 
                @click.stop="handleDelete"
              />
            </el-tooltip>
          </div>
        </div>

        <p class="mt-2 text-sm text-slate-600 line-clamp-2">{{ item.description || '暂无描述' }}</p>
        
        <!-- 模型信息 -->
        <div class="mt-3 flex items-center gap-2 text-xs text-slate-400">
          <span class="px-2 py-0.5 bg-slate-100 rounded">{{ item.model || 'qwen-plus' }}</span>
          <span>点击进入聊天</span>
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
.line-clamp-2 { 
  display: -webkit-box; 
  -webkit-line-clamp: 2; 
  -webkit-box-orient: vertical; 
  overflow: hidden; 
}
</style>
