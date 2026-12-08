<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import CrudPage from './components/crud-page.vue'
import * as jdApi from '/@/api/admin/jd'
import { listApi as classificationList } from '/@/api/admin/classification'
import { listApi as companyList } from '/@/api/admin/company'

const api = {
  list: jdApi.listApi,
  create: jdApi.createApi,
  update: jdApi.updateApi,
  remove: jdApi.deleteApi,
}

// 顶部筛选条件
const filters: any[] = [
  { label: '分类', name: 'classification', type: 'select', placeholder: '全部分类', optionsApi: classificationList, optionLabel: 'title', width: 150 },
  { label: '公司', name: 'company', type: 'select', placeholder: '全部公司', optionsApi: companyList, optionLabel: 'title', width: 170 },
  { label: '归属HR', name: 'user', type: 'select', placeholder: '全部HR', optionsApi: jdApi.hrListApi, optionLabel: 'label', width: 160 },
  { label: '状态', name: 'status', type: 'select', placeholder: '全部状态', options: [{ label: '上架', value: '0' }, { label: '下架', value: '1' }], width: 110 },
  { label: '招聘类型', name: 'recruit_type', type: 'select', placeholder: '全部招聘类型', options: [{ label: '校招', value: '校招' }, { label: '社招', value: '社招' }], width: 120 },
  { label: '岗位类型', name: 'jd_type', type: 'select', placeholder: '全部岗位类型', options: ['全职', '兼职', '实习', '实习生', '临时'].map((v) => ({ label: v, value: v })), width: 120 },
  { label: '学历', name: 'education', type: 'select', placeholder: '全部学历', options: ['不限', '高中', '中专', '专科', '本科', '硕士', '博士'].map((v) => ({ label: v, value: v })), width: 120 },
  { label: '地点', name: 'location', type: 'text', placeholder: '地点关键词', width: 150 },
]

const columns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '岗位名称', dataIndex: 'title', width: 160 },
  { title: '分类', dataIndex: 'classification_title', width: 110 },
  { title: '公司', dataIndex: 'company_title', width: 140 },
  { title: '归属HR', dataIndex: 'user_title', width: 110 },
  { title: '岗位类型', dataIndex: 'jd_type', width: 90, render: 'status', options: { '全职': '全职', '兼职': '兼职', '实习': '实习', '实习生': '实习生', '临时': '临时' } },
  { title: '薪资', dataIndex: 'salary', width: 110 },
  { title: '地点', dataIndex: 'location', width: 110 },
  { title: '学历', dataIndex: 'education', width: 90 },
  { title: '年龄', dataIndex: 'age', width: 90 },
  { title: '经验', dataIndex: 'work_expe', width: 100 },
  { title: '状态', dataIndex: 'status', render: 'status', options: { '0': '上架', '1': '下架' }, width: 90 },
  { title: '招聘类型', dataIndex: 'recruit_type_titles', width: 120 },
  { title: '创建时间', dataIndex: 'create_time', render: 'date', width: 110 },
]

const fields: any[] = [
  { label: '岗位名称', name: 'title', placeholder: '岗位名称', required: true },
  { label: '分类', name: 'classification', type: 'select', placeholder: '全部分类', optionsApi: classificationList, optionLabel: 'title', required: true },
  { label: '公司', name: 'company', type: 'select', placeholder: '全部公司', optionsApi: companyList, optionLabel: 'title' },
  { label: '归属HR', name: 'user', type: 'select', placeholder: '全部HR', optionsApi: jdApi.hrListApi, optionLabel: 'label', required: true },
  { label: '岗位类型', name: 'jd_type', type: 'select', placeholder: '全部岗位类型', required: true, options: ['全职', '兼职', '实习', '实习生', '临时'].map((v) => ({ label: v, value: v })) },
  { label: '工作地点', name: 'location', placeholder: '工作地点' },
  {
    label: '学历要求',
    name: 'education',
    type: 'select',
    placeholder: '全部学历',
    options: ['不限', '高中', '中专', '专科', '本科', '硕士', '博士'].map((v) => ({ label: v, value: v })),
  },
  {
    label: '年龄要求',
    name: 'age',
    type: 'select',
    placeholder: '全部年龄',
    options: ['不限', '18-25', '25-35', '35-45', '45岁以上'].map((v) => ({ label: v, value: v })),
  },
  {
    label: '经验要求',
    name: 'work_expe',
    type: 'select',
    placeholder: '全部经验',
    options: ['不限', '1-3年', '3-5年', '5年以上'].map((v) => ({ label: v, value: v })),
  },
  { label: '薪资下限(k)', name: 'salary_min', type: 'number' },
  { label: '薪资上限(k)', name: 'salary_max', type: 'number' },
  { label: '岗位职责', name: 'responsibilities', type: 'textarea', placeholder: '岗位职责' },
  { label: '任职要求', name: 'requirements', type: 'textarea', placeholder: '任职要求' },
  { label: '技能标签(JSON或逗号分隔)', name: 'skills', type: 'textarea', placeholder: '技能标签(JSON或逗号分隔)' },
  {
    label: '状态',
    name: 'status',
    type: 'select',
    placeholder: '全部状态',
    options: [{ label: '上架', value: '0' }, { label: '下架', value: '1' }],
  },
]

// 上下架切换：上架需二次确认（会对外展示），下架直接生效（可逆）
const togglingId = ref<number | null>(null)
const isOnline = (record: any) => String(record.status) === '0'

const applyStatus = async (record: any, status: '0' | '1') => {
  togglingId.value = record.id
  try {
    await jdApi.updateStatusApi({ id: record.id, status })
    message.success(status === '0' ? '已上架' : '已下架')
    // 就地更新该行状态，避免整表刷新造成的闪烁
    record.status = status
  } catch (err: any) {
    message.error(err?.msg || '操作失败')
  } finally {
    togglingId.value = null
  }
}

const onOffline = (record: any) => {
  applyStatus(record, '1')
}
</script>

<template>
  <CrudPage title="岗位管理" :api="api" :columns="columns" :fields="fields" :filters="filters" :grid="true" :actionWidth="210">
    <template #rowAction="{ record }">
      <a-popconfirm
        v-if="!isOnline(record)"
        title="确定上架该岗位？上架后将展示在招聘前台"
        ok-text="是"
        cancel-text="否"
        @confirm="applyStatus(record, '0')"
      >
        <a :class="['toggle-link', 'toggle-on', { 'is-loading': togglingId === record.id }]">上架</a>
      </a-popconfirm>
      <a
        v-else
        :class="['toggle-link', 'toggle-off', { 'is-loading': togglingId === record.id }]"
        @click="onOffline(record)"
      >下架</a>
    </template>
  </CrudPage>
</template>

<style scoped>
.toggle-link {
  cursor: pointer;
}

.toggle-on {
  color: #52c41a;
}

.toggle-off {
  color: #fa8c16;
}

.toggle-link.is-loading {
  opacity: 0.5;
  pointer-events: none;
}
</style>
