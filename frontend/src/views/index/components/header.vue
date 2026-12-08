<template>
  <div class="site-topbar">
    <div class="brand-block">
      <img :src="logoUrl" class="brand-logo" @click="jumpTo({ name: 'portal' })" />
    </div>

    <nav class="main-nav">
      <a
        v-for="link in primaryLinks"
        :key="link.label"
        :class="{ 'is-current': link.isActive(route) }"
        @click="jumpTo(link.target)"
      >{{ link.label }}</a>
    </nav>

    <div class="user-zone">
      <QuickNav :entries="quickEntries" :current-route="route" />

      <template v-if="user.user_token">
        <AccountDropdown
          :name="user.user_name || '未设置昵称'"
          :avatar="userAvatar"
          :role-label="roleLabel"
          :entries="accountEntries"
          logout-text="登出"
          @select="handleAccountAction"
          @logout="signOut"
        />
      </template>
      <template v-else>
        <button class="login-chip" @click="jumpTo({ name: 'login' })">登录</button>
      </template>

      <div class="notice-trigger" @click="noticeDrawerVisible = true">
        <MessageOutlined class="notice-icon" />
        <span class="unread-dot"></span>
      </div>

      <a-drawer
        title="系统消息"
        placement="right"
        wrap-class-name="system-notice-drawer"
        :closable="true"
        :maskClosable="true"
        :visible="noticeDrawerVisible"
        @close="noticeDrawerVisible = false"
      >
        <a-spin :spinning="noticesLoading" style="min-height: 200px;">
          <NoticeList :notices="notices" />
        </a-spin>
      </a-drawer>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { MessageOutlined } from '@ant-design/icons-vue'
import { useRoute, useRouter } from 'vue-router'
import { listApi } from '/@/api/index/system_notice'
import { detailApi as userDetailApi } from '/@/api/index/user'
import { useUserStore } from '/@/store'
import { useSiteLogo } from '/@/composables/use-site-logo'
const { logoUrl } = useSiteLogo()
import AccountDropdown from '/@/views/components/account-dropdown.vue'
import QuickNav from './header/quick-nav.vue'
import NoticeList from './header/notice-list.vue'

const router = useRouter()
const route = useRoute()
const user = useUserStore()

const isHrRole = computed(() => user.jd_role === '1')
const noticeChannel = computed(() =>
  isHrRole.value ? 'hr' : (user.user_token ? 'user' : 'all')
)
const roleLabel = computed(() => (isHrRole.value ? '企业HR' : '求职者'))
const userAvatar = ref('')

const accountEntries = computed(() => [
  { key: 'settings', label: '设置' }
])

const handleAccountAction = (key: string) => {
  if (key === 'settings') {
    jumpTo({ name: isHrRole.value ? 'hrcenter' : 'userSetting' })
  }
}

const primaryLinks = [
  { label: '首页', target: { name: 'portal' }, isActive: (r: any) => r.name === 'portal' },
  { label: '职位', target: { name: 'jdList' }, isActive: (r: any) => isJdList(r, '') },
  { label: '校招', target: { name: 'jdList', query: { recruit_type: '校招' } }, isActive: (r: any) => isJdList(r, '校招') },
  { label: '社招', target: { name: 'jdList', query: { recruit_type: '社招' } }, isActive: (r: any) => isJdList(r, '社招') }
]

const quickEntries = computed(() => {
  const make = (label: string, name: string) => ({
    label,
    isActive: (r: any) => r.name === name,
    navigate: () => jumpTo({ name })
  })
  if (isHrRole.value) {
    return [
      make('简历搜索', 'hrResumeSearchView'),
      make('沟通记录', 'hrCommunicationView'),
      make('收到的简历', 'receivedResumeList'),
      make('面试管理', 'interviewManageView'),
      make('我的面试', 'interviewerWorkspaceView'),
      make('岗位管理', 'myJdList'),
      make('公司资料', 'myCompanyView')
    ]
  }
  return [
    make('AI求职', 'aiSearchJdView'),
    make('沟通记录', 'userCommunicationView'),
    make('我的投递', 'mySubmitView'),
    make('我的面试', 'myInterviewView'),
    make('我的简历', 'resumeEditView')
  ]
})

function isJdList(r: any, recruitType: string) {
  return r.name === 'jdList' && (r.query.recruit_type || '') === recruitType
}

function jumpTo(target: any) {
  const guarded = [
    'aiSearchJdView', 'mySubmitView', 'resumeEditView', 'userCommunicationView',
    'hrResumeSearchView', 'hrCommunicationView', 'receivedResumeList', 'myJdList', 'myCompanyView',
    'interviewManageView', 'myInterviewView', 'interviewerWorkspaceView'
  ]
  if (guarded.includes(target.name) && !user.user_token) {
    router.push({ name: 'login' })
    return
  }
  if (target.query) {
    router.push(target)
  } else if (route.name !== target.name || route.query.recruit_type || route.query.favorite) {
    router.push({ name: target.name })
  }
}

const noticeDrawerVisible = ref(false)
const noticesLoading = ref(false)
const notices = ref<any[]>([])

async function loadNotices() {
  noticesLoading.value = true
  try {
    const response = await listApi({ source: noticeChannel.value })
    notices.value = response.data
  } catch (error) {
    console.error(error)
  } finally {
    noticesLoading.value = false
  }
}

function signOut() {
  user.logout().then(() => router.push({ name: 'portal' }))
}

async function loadAccountProfile() {
  if (!user.user_token) {
    userAvatar.value = ''
    return
  }
  try {
    const response = await userDetailApi({ id: user.user_id })
    const profile = response.data || {}
    if (profile.avatar) userAvatar.value = profile.avatar
    if (profile.nickname || profile.username) {
      user.user_name = profile.nickname || profile.username
    }
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  loadNotices()
  loadAccountProfile()
})
</script>

<style scoped lang="less">
.site-topbar {
  position: fixed;
  z-index: 16;
  top: 0;
  left: 0;
  display: flex;
  align-items: center;
  flex-direction: row;
  width: 100%;
  height: 56px;
  padding-left: 48px;
  border-bottom: 1px solid #cedce4;
  background: #fff;
}

.brand-block {
  margin-right: 24px;

  img {
    width: 32px;
    height: 32px;
    cursor: pointer;
  }
}

.main-nav {
  display: flex;
  align-items: center;
  gap: 28px;
  height: 32px;
  margin-left: 24px;

  a {
    color: #4d4d4d;
    font-size: 15px;
    line-height: 32px;
    cursor: pointer;
    transition: color 0.2s;

    &:hover {
      color: #4684e2;
    }

    &.is-current {
      color: #4684e2;
      font-weight: 600;
    }
  }
}

.user-zone {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
  flex-direction: row;
  gap: 20px;
  padding-right: 36px;

  button {
    border: none;
    outline: none;
    cursor: pointer;
  }

  img {
    cursor: pointer;
  }
}

.avatar-image {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  vertical-align: middle;
  cursor: pointer;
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

.login-chip {
  width: 66px;
  height: 32px;
  margin-left: 32px;
  border-radius: 32px;
  background: #4684e2;
  color: #fff;
  font-size: 14px;
  line-height: 32px;
  text-align: center;
  vertical-align: middle;
}

.notice-trigger {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  margin: 4px 0 0 4px;
  color: #6b7789;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
  transition: color 0.2s;

  &:hover {
    color: #4684e2;
  }
}

.notice-icon {
  font-size: 20px;
}

.unread-dot {
  position: absolute;
  top: 0;
  right: -4px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #4684e2;
}

</style>

<style lang="less">
.system-notice-drawer {
  .ant-drawer-header {
    padding-right: 50px;
  }

  .ant-drawer-close {
    position: absolute;
    top: 0;
    right: 0;
    width: 44px;
    height: 56px;
    margin-right: 0;
    color: #6b7789;

    &:hover {
      color: #4684e2;
      background: #f3f8ff;
    }
  }
}
</style>
