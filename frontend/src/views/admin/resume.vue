<script setup lang="ts">
import { ref } from 'vue'
import CrudPage from './components/crud-page.vue'
import ResumeDetailView from '/@/views/index/components/resume-detail-view.vue'
import * as resumeApi from '/@/api/admin/resume'
import { listApi as userList } from '/@/api/admin/usermanage'

const api = {
  list: resumeApi.listApi,
  create: resumeApi.createApi,
  update: resumeApi.updateApi,
  remove: resumeApi.deleteApi,
}

const columns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '姓名', dataIndex: 'name', width: 110 },
  { title: '所属用户', dataIndex: 'username', width: 130 },
  { title: '性别', dataIndex: 'sex', width: 80 },
  { title: '生日', dataIndex: 'birthday', width: 120 },
  { title: '学历', dataIndex: 'education', width: 110 },
  { title: '学校', dataIndex: 'school', width: 150 },
  { title: '手机号', dataIndex: 'mobile', width: 130 },
  { title: '邮箱', dataIndex: 'email', width: 170 },
  { title: '求职意向地', dataIndex: 'intention_city', width: 160 },
  { title: '期望薪酬(K/月)', dataIndex: 'expect_salary', width: 140 },
  { title: '期望岗位', dataIndex: 'expect_jd', width: 200 },
]

const fields: any[] = [
  { label: '姓名', name: 'name', required: true },
  { label: '所属用户', name: 'user', type: 'select', optionsApi: userList, optionLabel: 'username' },
  { label: '性别', name: 'sex', type: 'select', options: [{label:'男',value:'男'},{label:'女',value:'女'}] },
  { label: '生日', name: 'birthday' },
  { label: '学历', name: 'education' },
  { label: '学校', name: 'school' },
  { label: '手机号', name: 'mobile' },
  { label: '邮箱', name: 'email' },
  { label: '求职意向地', name: 'intention_city' },
  { label: '期望薪酬(K/月)', name: 'expect_salary' },
  { label: '期望岗位(逗号分隔)', name: 'expect_jd' },
  { label: '教育经历(JSON)', name: 'educations', type: 'textarea' },
  { label: '工作经历(JSON)', name: 'works', type: 'textarea' },
  { label: '项目经历(JSON)', name: 'projects', type: 'textarea' },
  { label: '封面图片', name: 'cover', type: 'file' },
]

const detailVisible = ref(false)
const detail = ref<any>(null)

function openView(record: any) {
  detail.value = record
  detailVisible.value = true
}
</script>

<template>
  <div>
    <CrudPage
      title="简历管理"
      :api="api"
      :columns="columns"
      :fields="fields"
      :grid="true"
      :viewable="true"
      :action-width="200"
      @view="openView"
    />
    <ResumeDetailView v-model:visible="detailVisible" :resume="detail" />
  </div>
</template>
