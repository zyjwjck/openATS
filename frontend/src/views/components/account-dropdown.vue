<template>
  <a-dropdown trigger="click" placement="bottomRight">
    <div class="account-trigger">
      <img v-if="avatarUrl" :src="avatarUrl" class="account-avatar" alt="用户头像" @error="handleAvatarError">
      <a-avatar v-else class="account-avatar account-avatar-fallback" :style="{ backgroundColor: '#4684e2' }">
        {{ displayName.charAt(0) }}
      </a-avatar>
      <span class="account-name">{{ displayName }}</span>
      <DownOutlined class="account-caret" />
    </div>
    <template #overlay>
      <a-menu class="account-menu">
        <a-menu-item disabled class="account-info-item">
          <span class="account-identity">{{ displayName }}（{{ roleLabel }}）</span>
        </a-menu-item>
        <a-menu-item v-for="entry in entries" :key="entry.key" @click="emit('select', entry.key)">
          <span class="account-action">{{ entry.label }}</span>
        </a-menu-item>
        <a-menu-divider />
        <a-menu-item @click="emit('logout')">
          <span class="account-action account-logout">
            <LogoutOutlined />
            {{ logoutText }}
          </span>
        </a-menu-item>
      </a-menu>
    </template>
  </a-dropdown>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { DownOutlined, LogoutOutlined } from '@ant-design/icons-vue'
import { BASE_URL } from '/@/store/constants'
import defaultAvatar from '/@/assets/images/avatar.jpg'

interface AccountEntry {
  key: string
  label: string
}

const props = withDefaults(defineProps<{
  name?: string
  roleLabel?: string
  avatar?: string
  entries?: AccountEntry[]
  logoutText?: string
}>(), {
  name: '未登录',
  roleLabel: '用户',
  avatar: '',
  entries: () => [],
  logoutText: '退出登录'
})

const emit = defineEmits<{
  (event: 'select', key: string): void
  (event: 'logout'): void
}>()

const displayName = computed(() => props.name || '未设置昵称')
const avatarLoadFailed = ref(false)

watch(() => props.avatar, () => {
  avatarLoadFailed.value = false
})

function normalizeAvatar(value: string) {
  if (!value) return ''
  if (/^(https?:|data:|blob:)/i.test(value)) return value
  if (value.startsWith('/src/') || value.startsWith('/assets/')) return value
  if (value.startsWith('/upload/')) return `${BASE_URL}${value}`
  if (value.startsWith('upload/')) return `${BASE_URL}/${value}`
  if (value.startsWith('/')) return `${BASE_URL}${value}`
  return `${BASE_URL}/upload/${value}`
}

const avatarUrl = computed(() => {
  if (avatarLoadFailed.value) return defaultAvatar
  return normalizeAvatar(props.avatar) || defaultAvatar
})

function handleAvatarError() {
  avatarLoadFailed.value = true
}
</script>

<style scoped lang="less">
.account-trigger {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 4px 8px;
  border-radius: 20px;
  color: #4d4d4d;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;

  &:hover {
    background: #f3f8ff;
    color: #4684e2;
  }
}

.account-avatar {
  width: 32px;
  height: 32px;
  flex: none;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #eef4ff;
}

.account-avatar-fallback {
  font-weight: 600;
}

.account-name {
  max-width: 120px;
  overflow: hidden;
  font-size: 14px;
  line-height: 32px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.account-caret {
  font-size: 10px;
  color: #8a94a6;
}

.account-menu {
  min-width: 180px;
}

.account-info-item {
  height: auto !important;
  padding: 10px 16px !important;
  color: rgba(0, 0, 0, 0.85) !important;
  cursor: default !important;
  opacity: 1 !important;

  &:hover {
    background: transparent !important;
  }
}

.account-identity {
  display: inline-block;
  max-width: 100%;
  overflow: hidden;
  color: rgba(0, 0, 0, 0.85);
  font-size: 14px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.account-action {
  color: #4e5969;
}

.account-logout {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

@media (max-width: 900px) {
  .account-name {
    display: none;
  }
}
</style>
