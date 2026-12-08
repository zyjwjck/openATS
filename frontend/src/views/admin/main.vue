<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  DashboardOutlined,
  SolutionOutlined,
  BankOutlined,
  ProfileOutlined,
  UserOutlined,
  AppstoreOutlined,
  TagsOutlined,
  PictureOutlined,
  SoundOutlined,
  LoginOutlined,
  FileDoneOutlined,
  WarningOutlined,
  UnorderedListOutlined,
  DesktopOutlined,
  EditOutlined,
  RobotOutlined,
} from '@ant-design/icons-vue'
import {
  ADMIN_USER_AVATAR,
  ADMIN_USER_ID,
  ADMIN_USER_NAME,
  ADMIN_USER_TOKEN
} from '/@/store/constants'
import AccountDropdown from '/@/views/components/account-dropdown.vue'
import { useSiteLogo } from '/@/composables/use-site-logo'

const { logoUrl } = useSiteLogo()
const route = useRoute()
const router = useRouter()

const menus = [
  { path: '/admin/dashboard', label: '数据总览', icon: DashboardOutlined },
  { path: '/admin/jdlist', label: '岗位管理', icon: SolutionOutlined },
  { path: '/admin/companyManage', label: '公司管理', icon: BankOutlined },
  { path: '/admin/usermanage', label: '用户管理', icon: UserOutlined },  
  { path: '/admin/resume', label: '人才简历库', icon: ProfileOutlined },
  { path: '/admin/interviewRules', label: '面试规则', icon: SolutionOutlined },  
  { path: '/admin/promptConfig', label: '提示词配置', icon: EditOutlined },
  { path: '/admin/modelConfig', label: '模型配置', icon: RobotOutlined },
  { path: '/admin/labelManage', label: '标签/分类', icon: TagsOutlined },
  { path: '/admin/haibao', label: '海报管理', icon: PictureOutlined },
  { path: '/admin/system_notice', label: '系统通知', icon: SoundOutlined },
  { path: '/admin/sysLog', label: '系统日志', icon: UnorderedListOutlined },
  { path: '/admin/sysInfo', label: '系统信息', icon: DesktopOutlined },

]

const selectedKeys = computed(() => [route.path])
const currentName = computed(() => menus.find((m) => m.path === route.path)?.label || '管理后台')
const adminName = ref(localStorage.getItem(ADMIN_USER_NAME) || '管理员')
const adminAvatar = ref(localStorage.getItem(ADMIN_USER_AVATAR) || '')
const adminEntries = [{ key: 'portal', label: '招聘系统首页' }]

const go = (path: string) => router.push(path)

const handleAccountAction = (key: string) => {
  if (key === 'portal') window.open('/zhaopin', '_blank')
}

const logout = () => {
  localStorage.removeItem(ADMIN_USER_TOKEN)
  localStorage.removeItem(ADMIN_USER_ID)
  localStorage.removeItem(ADMIN_USER_NAME)
  localStorage.removeItem(ADMIN_USER_AVATAR)
  router.push('/adminLogin')
}
</script>

<template>
  <div class="admin-layout">
    <aside class="sidebar">
      <div class="brand" @click="go('/admin/dashboard')">
        <img :src="logoUrl" class="brand-logo" alt="站点 Logo">
        <span class="brand-text">招聘管理平台</span>
      </div>
      <a-menu class="side-menu" mode="inline" theme="light" :selected-keys="selectedKeys">
        <a-menu-item v-for="m in menus" :key="m.path" @click="go(m.path)">
          <template #icon><component :is="m.icon" /></template>
          {{ m.label }}
        </a-menu-item>
      </a-menu>
    </aside>
    <div class="main-area">
      <header class="topbar">
        <span class="page-title">{{ currentName }}</span>
        <div class="top-right">
          <AccountDropdown
            :name="adminName"
            :avatar="adminAvatar"
            role-label="管理员"
            :entries="adminEntries"
            logout-text="退出登录"
            @select="handleAccountAction"
            @logout="logout"
          />
        </div>
      </header>
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f6f8;
}
.sidebar {
  width: 216px;
  flex: 0 0 216px;
  background: #fff;
  border-right: 1px solid #eef0f3;
  height: 100vh;
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
}
.brand {
  height: 64px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 20px;
  cursor: pointer;
  border-bottom: 1px solid #f0f2f5;
  .brand-logo {
    width: 32px;
    height: 32px;
    flex: none;
    object-fit: contain;
    border-radius: 8px;
    background: #f5f8ff;
  }
  .brand-text {
    color: #1f2329;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.5px;
  }
}
.side-menu {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  border-right: 0;
  background: transparent;
  padding: 12px 0;
  :deep(.ant-menu-item) {
    border-radius: 8px;
    margin: 3px 12px;
    height: 44px;
    line-height: 44px;
    color: #4e5969;
    .anticon {
      color: #8a94a6;
    }
  }
  :deep(.ant-menu-item-selected) {
    background: #e8f3ff;
    color: #1772f6;
    font-weight: 600;
    .anticon {
      color: #1772f6;
    }
    &::after {
      display: none;
    }
  }
}
.main-area {
  flex: 1;
  min-width: 0;
}
.topbar {
  height: 64px;
  padding: 0 28px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #eceef1;
}
.page-title {
  font-size: 17px;
  font-weight: 600;
  color: #1a1a1a;
}
.top-right {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 14px;
  color: #555;
  .home-link,
  .logout {
    color: #1772f6;
    cursor: pointer;
    &:hover {
      text-decoration: underline;
    }
  }
  .avatar {
    color: #fff;
    font-weight: 600;
  }
  .admin-name {
    color: #333;
  }
}
.divider {
  color: #e3e6ea;
}
.content {
  margin: 24px;
  padding: 24px;
  min-height: calc(100vh - 112px);
  background: #fff;
  border: 1px solid #eceef1;
  border-radius: 10px;
}
</style>
