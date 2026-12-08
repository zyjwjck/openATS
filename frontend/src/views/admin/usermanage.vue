<script setup lang="ts">
import { ref } from 'vue'
import CrudPage from './components/crud-page.vue'
import { useTabQuery } from '/@/composables/use-tab-query'
import * as usermanageApi from '/@/api/admin/usermanage'
import * as jobSeekerApi from '/@/api/admin/job_seeker'
import { listApi as companyList } from '/@/api/admin/company'
import { resetPwdApi } from '/@/api/admin/usermanage'
import { message } from 'ant-design-vue'

const activeTab = useTabQuery(['hr', 'seeker'], 'hr')

const hrApi = {
  list: usermanageApi.listApi,
  create: usermanageApi.createApi,
  update: usermanageApi.updateApi,
  remove: usermanageApi.deleteApi,
}

const hrFilters: any[] = [
  {
    label: '状态',
    name: 'status',
    type: 'select',
    options: [{ label: '启用', value: '0' }, { label: '停用', value: '1' }],
    width: 140,
  },
]

const hrColumns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '用户名', dataIndex: 'username', width: 140 },
  { title: '昵称', dataIndex: 'nickname', width: 120 },
  { title: '角色', dataIndex: 'role', render: 'status', options: { '1': '管理员', '2': 'HR', '3': '管理员' }, width: 90 },
  { title: '所属子公司', dataIndex: 'company_title', width: 160 },
  { title: '状态', dataIndex: 'status', render: 'status', options: { '0': '启用', '1': '停用' }, width: 90 },
  { title: '手机号', dataIndex: 'mobile', width: 130 },
  { title: '邮箱', dataIndex: 'email', width: 170 },
  { title: '注册时间', dataIndex: 'create_time', render: 'date', width: 170 },
]

const hrFields: any[] = [
  { label: '用户名', name: 'username', required: true, placeholder: '新增时填写' },
  { label: '密码', name: 'password', type: 'password', required: true, placeholder: '新增必填，编辑留空表示不修改' },
  {
    label: '角色',
    name: 'role',
    type: 'select',
    options: [
      { label: '管理员', value: '1' },
      { label: 'HR', value: '2' },
    ],
  },
  {
    label: '所属子公司',
    name: 'company',
    type: 'select',
    optionsApi: companyList,
    optionLabel: 'title',
  },
  {
    label: '状态',
    name: 'status',
    type: 'select',
    options: [{ label: '启用', value: '0' }, { label: '停用', value: '1' }],
  },
  { label: '昵称', name: 'nickname' },
  { label: '手机号', name: 'mobile' },
  { label: '邮箱', name: 'email' },
  {
    label: '性别',
    name: 'gender',
    type: 'select',
    options: [{ label: '男', value: 'M' }, { label: '女', value: 'F' }],
  },
  { label: '个人简介', name: 'description', type: 'textarea' },
]

const seekerApi = {
  list: jobSeekerApi.listApi,
  create: jobSeekerApi.createApi,
  update: jobSeekerApi.updateApi,
  remove: jobSeekerApi.deleteApi,
}

const seekerColumns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '用户名', dataIndex: 'username', width: 140 },
  { title: '昵称', dataIndex: 'nickname', width: 120 },
  { title: '账号状态', dataIndex: 'status', render: 'status', options: { '0': '正常', '1': '封号' }, width: 100 },
  { title: '入职状态', dataIndex: 'employment_status', render: 'status', options: { '0': '未入职', '1': '已入职', '2': '已离职' }, width: 100 },
  { title: '手机号', dataIndex: 'mobile', width: 130 },
  { title: '邮箱', dataIndex: 'email', width: 170 },
  { title: '注册时间', dataIndex: 'create_time', render: 'date', width: 170 },
]

const seekerFields: any[] = [
  { label: '用户名', name: 'username', required: true, placeholder: '新增时填写' },
  { label: '密码', name: 'password', type: 'password', required: true, placeholder: '新增必填，编辑留空表示不修改' },
  {
    label: '账号状态',
    name: 'status',
    type: 'select',
    options: [{ label: '正常', value: '0' }, { label: '封号', value: '1' }],
  },
  {
    label: '入职状态',
    name: 'employment_status',
    type: 'select',
    options: [{ label: '未入职', value: '0' }, { label: '已入职', value: '1' }, { label: '已离职', value: '2' }],
  },
  { label: '昵称', name: 'nickname' },
  { label: '手机号', name: 'mobile' },
  { label: '邮箱', name: 'email' },
  {
    label: '性别',
    name: 'gender',
    type: 'select',
    options: [{ label: '男', value: 'M' }, { label: '女', value: 'F' }],
  },
  { label: '个人简介', name: 'description', type: 'textarea' },
]

// 密码重置弹窗（管理员免原密码）
const pwdModalVisible = ref(false)
const pwdRecord = ref<any>(null)
const pwdNew = ref('')
const pwdConfirm = ref('')
const pwdSubmitting = ref(false)

const openPwdChange = (record: any) => {
  pwdRecord.value = record
  pwdNew.value = ''
  pwdConfirm.value = ''
  pwdModalVisible.value = true
}

const submitPwdChange = async () => {
  if (!pwdNew.value || !pwdConfirm.value) {
    message.warning('请填写完整')
    return
  }
  if (pwdNew.value !== pwdConfirm.value) {
    message.warning('两次密码不一致')
    return
  }
  pwdSubmitting.value = true
  try {
    await resetPwdApi(
      { id: pwdRecord.value.id },
      { newPassword1: pwdNew.value, newPassword2: pwdConfirm.value },
    )
    message.success('密码重置成功')
    pwdModalVisible.value = false
  } catch (err: any) {
    message.warn(err?.msg || '重置失败')
  } finally {
    pwdSubmitting.value = false
  }
}
</script>

<template>
  <div class="user-tabs">
    <a-tabs v-model:activeKey="activeTab">
      <a-tab-pane key="hr" tab="HR / 管理员">
        <CrudPage
          title="用户管理"
          :api="hrApi"
          :columns="hrColumns"
          :fields="hrFields"
          :filters="hrFilters"
          :show-change-pwd="true"
          @change-pwd="openPwdChange"
        />
      </a-tab-pane>
      <a-tab-pane key="seeker" tab="求职者">
        <CrudPage title="求职者管理" :api="seekerApi" :columns="seekerColumns" :fields="seekerFields" />
      </a-tab-pane>
    </a-tabs>

    <a-modal
      v-model:visible="pwdModalVisible"
      title="重置密码"
      :confirm-loading="pwdSubmitting"
      ok-text="确认"
      cancel-text="取消"
      @ok="submitPwdChange"
    >
      <a-form :layout="false">
        <a-form-item label="新密码">
          <a-input v-model:value="pwdNew" type="password" placeholder="请输入新密码" />
        </a-form-item>
        <a-form-item label="确认新密码">
          <a-input v-model:value="pwdConfirm" type="password" placeholder="请再次输入新密码" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<style scoped lang="less">
.user-tabs {
  :deep(.ant-tabs-nav) {
    margin-bottom: 12px;
  }
}
.change-pwd-btn {
  margin-left: 8px;
}
</style>