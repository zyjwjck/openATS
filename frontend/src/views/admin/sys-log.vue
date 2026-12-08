<script setup lang="ts">
import { ref } from 'vue'
import CrudPage from './components/crud-page.vue'
import { listLoginLogApi, listOpLogListApi, listErrorLogListApi } from '/@/api/admin/log'

// 系统日志：登录 / 操作 / 错误 三类，默认展示登录日志
const activeKey = ref<'login' | 'op' | 'error'>('login')

const PAGE_LABELS: Record<string, string> = {
  '/zhaopin': '首页',
  '/zhaopin/index': '首页',
  '/zhaopin/jdList': '岗位列表',
  '/zhaopin/jdDetail': '岗位详情',
  '/zhaopin/search': '岗位搜索',
  '/zhaopin/aiSearchJd': 'AI求职',
  '/zhaopin/mySubmit': '我的投递',
  '/zhaopin/resume': '我的简历',
  '/zhaopin/communication': '沟通记录',
  '/zhaopin/hrCommunication': 'HR沟通记录',
  '/zhaopin/hrResumeSearch': '全网简历搜索',
  '/zhaopin/receivedResumes': '收到的简历',
  '/zhaopin/myJds': '岗位管理',
  '/zhaopin/myCompany': '公司资料',
  '/zhaopin/hrcenter/userInfoEditView': '个人信息设置',
  '/zhaopin/userSetting/userInfoSetting': '个人信息设置',
  '/admin/dashboard': '控制台',
  '/admin/jdlist': '岗位管理',
  '/admin/companyManage': '公司管理',
  '/admin/resume': '简历管理',
  '/admin/usermanage': '用户管理',
  '/admin/promptConfig': '提示词配置',
  '/admin/modelConfig': '模型配置',
  '/admin/labelManage': '标签管理',
  '/admin/haibao': '海报管理',
  '/admin/system_notice': '系统公告',
  '/admin/sysLog': '系统日志',
  '/admin/sysInfo': '系统信息',
}
const formatPage = (page: string) => {
  if (!page) return '--'
  return PAGE_LABELS[page] || page
}

const loginApi = { list: listLoginLogApi }
const loginColumns = [
  { title: 'ID', dataIndex: 'id', width: 80 },
  { title: '登录账号', dataIndex: 'username', width: 160 },
  { title: '同意隐私协议', dataIndex: 'privacy_agreed', width: 120, render: 'status', options: { 'true': '已同意', 'false': '未同意' } },
  { title: 'IP 地址', dataIndex: 'ip', width: 160 },
  { title: '浏览器信息', dataIndex: 'ua', render: 'ellipsis', width: 360 },
  { title: '登录时间', dataIndex: 'log_time', width: 190 },
]

const withPageLabel = (request: (params: any) => Promise<any>) => async (params: any) => {
  const res = await request(params)
  if (res && Array.isArray(res.data)) {
    return { ...res, data: res.data.map((row: any) => ({ ...row, page: formatPage(row.page) })) }
  }
  return res
}

const opApi = { list: withPageLabel(listOpLogListApi) }
const opColumns = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '操作用户', dataIndex: 'username', width: 110 },
  { title: '角色', dataIndex: 'role', width: 90 },
  { title: '发生页面', dataIndex: 'page', render: 'ellipsis', width: 170 },
  { title: '来源 IP', dataIndex: 're_ip', width: 130 },
  { title: '请求地址', dataIndex: 're_url', render: 'ellipsis', width: 240 },
  { title: '方法', dataIndex: 're_method', width: 80 },
  { title: '请求内容', dataIndex: 're_content', render: 'ellipsis', width: 240 },
  { title: '耗时(ms)', dataIndex: 'access_time', width: 100 },
  { title: '时间', dataIndex: 're_time', width: 170 },
]

const errorApi = { list: withPageLabel(listErrorLogListApi) }
const errorColumns = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '用户', dataIndex: 'username', width: 110 },
  { title: '角色', dataIndex: 'role', width: 90 },
  { title: '发生页面', dataIndex: 'page', render: 'ellipsis', width: 170 },
  { title: '来源 IP', dataIndex: 'ip', width: 130 },
  { title: '请求地址', dataIndex: 'url', render: 'ellipsis', width: 240 },
  { title: '方法', dataIndex: 'method', width: 80 },
  { title: '错误信息', dataIndex: 'content', render: 'ellipsis', width: 280 },
  { title: '发生时间', dataIndex: 'log_time', width: 170 },
]
</script>

<template>
  <div class="sys-log">
    <div class="log-nav">
      <span class="log-nav-title">系统日志</span>
      <a-radio-group v-model:value="activeKey" button-style="solid" size="small">
        <a-radio-button value="login">登录日志</a-radio-button>
        <a-radio-button value="op">操作日志</a-radio-button>
        <a-radio-button value="error">错误日志</a-radio-button>
      </a-radio-group>
    </div>

    <CrudPage
        v-if="activeKey === 'login'"
        title="登录日志"
        :api="loginApi"
        :columns="loginColumns"
        :read-only="true"
    />
    <CrudPage
        v-else-if="activeKey === 'op'"
        title="操作日志"
        :api="opApi"
        :columns="opColumns"
        :read-only="true"
        :searchable="false"
    />
    <CrudPage
        v-else-if="activeKey === 'error'"
        title="错误日志"
        :api="errorApi"
        :columns="errorColumns"
        :read-only="true"
        :searchable="false"
    />
  </div>
</template>

<style scoped>
.sys-log {
  display: flex;
  flex-direction: column;
}
.log-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}
.log-nav-title {
  font-size: 16px;
  font-weight: 600;
  color: #152844;
}
</style>
