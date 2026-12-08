<script setup lang="ts">
import CrudPage from './components/crud-page.vue'
import * as systemNoticeApi from '/@/api/admin/system_notice'

const api = {
  list: systemNoticeApi.listApi,
  create: systemNoticeApi.createApi,
  update: systemNoticeApi.updateApi,
  remove: systemNoticeApi.deleteApi,
}
const columns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 80 },
  { title: '公告标题', dataIndex: 'title', width: 220 },
  { title: '公告内容', dataIndex: 'content', render: 'ellipsis', width: 360 },
  { title: '接收对象', dataIndex: 'source', width: 120, render: 'status', options: { all: '全部', hr: '招聘方(HR)', user: '求职者' } },
  { title: '定时发送', dataIndex: 'is_pending', width: 100, render: 'status', options: { true: '定时', false: '立即' } },
  { title: '发布时间', dataIndex: 'create_time', width: 180 },
]
const fields: any[] = [
  { label: '公告标题', name: 'title', required: true },
  { label: '公告内容', name: 'content', type: 'textarea', required: true },
  {
    label: '接收对象',
    name: 'source',
    type: 'select',
    required: true,
    options: [
      { label: '全部', value: 'all' },
      { label: '招聘方(HR)', value: 'hr' },
      { label: '求职者', value: 'user' },
    ],
  },
  {
    label: '定时发送',
    name: 'is_pending',
    type: 'switch',
    options: [{ label: '立即发送', value: false }, { label: '定时发送', value: true }],
  },
  {
    label: '发送时间',
    name: 'send_time',
    type: 'datetime',
    placeholder: '选择发送时间，留空则立即发送',
  },
]
</script>

<template>
  <CrudPage title="系统通知" :api="api" :columns="columns" :fields="fields" />
</template>