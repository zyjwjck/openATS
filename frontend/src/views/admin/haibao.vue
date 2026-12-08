<script setup lang="ts">
import CrudPage from './components/crud-page.vue'
import * as haibaoApi from '/@/api/admin/haibao'

const api = {
  list: haibaoApi.listApi,
  create: haibaoApi.createApi,
  update: haibaoApi.updateApi,
  remove: haibaoApi.deleteApi,
}
const columns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 80 },
  { title: '海报图片', dataIndex: 'image', render: 'image', width: 120 },
  { title: '展示位置', dataIndex: 'position', width: 100 },
  { title: '跳转链接', dataIndex: 'link', render: 'ellipsis', width: 320 },
  { title: '创建时间', dataIndex: 'create_time', width: 180 },
]
const fields: any[] = [
  {
    label: '展示位置', name: 'position', type: 'select',
    options: [
      { label: '全部位置', value: '全部' },
      { label: '首页', value: '首页' },
      { label: '校招列表', value: '校招' },
      { label: '社招列表', value: '社招' },
    ],
  },
  { label: '跳转链接', name: 'link' },
  { label: '海报图片', name: 'image', type: 'file' },
]
</script>

<template>
  <CrudPage title="海报管理" :api="api" :columns="columns" :fields="fields" :searchable="false" :default-values="{ position: '全部' }" />
</template>
