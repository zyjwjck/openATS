<script setup lang="ts">
import { computed } from 'vue'
import CrudPage from './components/crud-page.vue'
import SchoolLabelPanel from './components/school-label-panel.vue'
import { useTabQuery } from '/@/composables/use-tab-query'
import * as labelApi from '/@/api/admin/label'
import * as classificationApi from '/@/api/admin/classification'

const labelApiBundle = {
  list: labelApi.listApi,
  create: labelApi.createApi,
  update: labelApi.updateApi,
  remove: labelApi.deleteApi,
}
const classificationApiBundle = {
  list: classificationApi.listApi,
  create: classificationApi.createApi,
  update: classificationApi.updateApi,
  remove: classificationApi.deleteApi,
}

const tabs = [
  { key: 'label', label: '岗位标签管理' },
  { key: 'status', label: '简历处理状态' },
  { key: 'classification', label: '岗位分类管理' },
  { key: 'skillCategory', label: '技能大类' },
  { key: 'skill', label: '技能标签管理' },
  { key: 'schoolLabel', label: '院校标签' },
]

const activeType = useTabQuery(tabs.map(t => t.key), 'label')

const apiType = computed(() => {
  if (activeType.value === 'skillCategory') return 'skill_category'
  if (activeType.value === 'schoolGroup') return 'school_group'
  if (activeType.value === 'school') return 'school'
  return activeType.value
})
const isClassification = computed(() => activeType.value === 'classification')
const isStatus = computed(() => activeType.value === 'status')
const isSkill = computed(() => activeType.value === 'skill')
const isSchoolLabel = computed(() => activeType.value === 'schoolLabel')
const apiParams = computed(() => (isClassification.value ? {} : { type: apiType.value }))

const skillCategoryOptionsApi = (params: any) => labelApi.listApi({ ...params, type: 'skill_category' })

const baseColumns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 90 },
  { title: '名称', dataIndex: 'title', width: 260 },
  { title: '创建时间', dataIndex: 'create_time', width: 200 },
]
const columns = computed<any[]>(() => {
  if (isStatus.value) {
    return [
      ...baseColumns.slice(0, 2),
      { title: '流程是否结束', dataIndex: 'flow_finished', render: 'status', options: { '1': '是', '0': '否' }, width: 130 },
      ...baseColumns.slice(2),
    ]
  }
  if (isSkill.value) {
    return [
      ...baseColumns.slice(0, 2),
      { title: '所属大类', dataIndex: 'parent_title', width: 160 },
      ...baseColumns.slice(2),
    ]
  }
  return baseColumns
})

const baseFields: any[] = [{ label: '名称', name: 'title', required: true }]
const fields = computed<any[]>(() => {
  if (isStatus.value) {
    return [
      ...baseFields,
      {
        label: '流程是否结束',
        name: 'flow_finished',
        type: 'select',
        options: [{ label: '是', value: '1' }, { label: '否', value: '0' }],
      },
    ]
  }
  if (isSkill.value) {
    return [
      ...baseFields,
      {
        label: '所属大类',
        name: 'parent',
        type: 'select',
        optionsApi: skillCategoryOptionsApi,
        optionLabel: 'title',
        placeholder: '可不选',
      },
    ]
  }
  return baseFields
})

const filters = computed<any[]>(() => {
  if (!isSkill.value) return []
  return [
    {
      label: '所属大类',
      name: 'parent',
      type: 'select',
      optionsApi: skillCategoryOptionsApi,
      optionLabel: 'title',
      placeholder: '所属大类：全部',
      width: 180,
    },
  ]
})

const titleMap: Record<string, string> = {
  label: '岗位标签管理',
  status: '简历处理状态',
  classification: '岗位分类管理',
  skillCategory: '技能大类管理',
  skill: '技能标签管理',
  schoolLabel: '院校标签管理',
}
</script>

<template>
  <div class="label-page">
    <a-tabs v-model:activeKey="activeType" class="label-tabs">
      <a-tab-pane v-for="t in tabs" :key="t.key" :tab="t.label" />
    </a-tabs>
    <SchoolLabelPanel v-if="isSchoolLabel" />
    <CrudPage
      v-else
      :key="activeType"
      :title="titleMap[activeType] || '岗位标签管理'"
      :api="isClassification ? classificationApiBundle : labelApiBundle"
      :columns="columns"
      :fields="fields"
      :filters="filters"
      :listParams="apiParams"
      :defaultValues="apiParams"
    />
  </div>
</template>

<style scoped>
.label-page {
  .label-tabs {
    margin-bottom: 4px;
    :deep(.ant-tabs-nav) {
      margin-bottom: 12px;
    }
  }
}
</style>
