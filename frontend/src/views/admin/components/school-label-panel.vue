<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { message } from 'ant-design-vue'
import * as labelApi from '/@/api/admin/label'

const UNASSIGNED = '__none__'
const groups = ref<any[]>([])
const values = ref<any[]>([])
const selectedGroupId = ref<any>(UNASSIGNED)
const groupLoading = ref(false)
const valueLoading = ref(false)

const groupModal = reactive({ open: false, editing: false, id: null as any, title: '' })
const valueModal = reactive({ open: false, editing: false, id: null as any, title: '', parent: null as any })

const groupOptions = computed(() => [
  { id: UNASSIGNED, title: '未分组' },
  ...groups.value.map((item) => ({ id: item.id, title: item.title })),
])
const currentGroupName = computed(() =>
  groupOptions.value.find((item) => item.id === selectedGroupId.value)?.title || '未分组'
)
const valueColumns = [
  { title: 'ID', dataIndex: 'id', key: 'id', width: 90 },
  { title: '取值名称', dataIndex: 'title', key: 'title' },
  { title: '操作', dataIndex: 'action', key: 'action', width: 140, align: 'center' },
]

const loadValues = async () => {
  valueLoading.value = true
  try {
    const params: any = { type: 'school' }
    if (selectedGroupId.value === UNASSIGNED) params.parent = 'none'
    else if (selectedGroupId.value) params.parent = selectedGroupId.value
    const res = await labelApi.listApi(params)
    values.value = Array.isArray(res?.data) ? res.data : []
  } finally {
    valueLoading.value = false
  }
}

const loadGroups = async () => {
  groupLoading.value = true
  try {
    const res = await labelApi.listApi({ type: 'school_group' })
    groups.value = Array.isArray(res?.data) ? res.data : []
    if (!groupOptions.value.some((item) => item.id === selectedGroupId.value)) {
      selectedGroupId.value = groups.value[0]?.id || UNASSIGNED
    }
    await loadValues()
  } finally {
    groupLoading.value = false
  }
}

const selectGroup = (id: any) => {
  if (selectedGroupId.value === id) return
  selectedGroupId.value = id
  loadValues()
}

const openGroupCreate = () => {
  groupModal.open = true
  groupModal.editing = false
  groupModal.id = null
  groupModal.title = ''
}

const openGroupEdit = (group: any) => {
  groupModal.open = true
  groupModal.editing = true
  groupModal.id = group.id
  groupModal.title = group.title || ''
}

const saveGroup = async () => {
  const title = groupModal.title.trim()
  if (!title) {
    message.warn('请输入分组名称')
    return
  }
  const payload = { title, type: 'school_group' }
  if (groupModal.editing) {
    await labelApi.updateApi({ id: groupModal.id }, payload)
  } else {
    await labelApi.createApi(payload)
  }
  message.success(groupModal.editing ? '更新成功' : '创建成功')
  groupModal.open = false
  await loadGroups()
}

const deleteGroup = async (group: any) => {
  await labelApi.deleteApi({ ids: group.id })
  message.success('删除成功')
  if (selectedGroupId.value === group.id) selectedGroupId.value = UNASSIGNED
  await loadGroups()
}

const openValueCreate = () => {
  valueModal.open = true
  valueModal.editing = false
  valueModal.id = null
  valueModal.title = ''
  valueModal.parent = selectedGroupId.value === UNASSIGNED ? null : selectedGroupId.value
}

const openValueEdit = (value: any) => {
  valueModal.open = true
  valueModal.editing = true
  valueModal.id = value.id
  valueModal.title = value.title || ''
  valueModal.parent = value.parent || null
}

const saveValue = async () => {
  const title = valueModal.title.trim()
  if (!title) {
    message.warn('请输入取值名称')
    return
  }
  const payload = {
    title,
    type: 'school',
    parent: valueModal.parent === UNASSIGNED ? null : valueModal.parent,
  }
  if (valueModal.editing) {
    await labelApi.updateApi({ id: valueModal.id }, payload)
  } else {
    await labelApi.createApi(payload)
  }
  message.success(valueModal.editing ? '更新成功' : '创建成功')
  valueModal.open = false
  await loadValues()
}

const deleteValue = async (value: any) => {
  await labelApi.deleteApi({ ids: value.id })
  message.success('删除成功')
  await loadValues()
}

onMounted(loadGroups)
</script>

<template>
  <div class="school-label-panel">
    <div class="panel group-panel">
      <div class="panel-header">
        <h3>院校标签分组</h3>
        <a-button type="primary" size="small" @click="openGroupCreate">新增分组</a-button>
      </div>
      <a-spin :spinning="groupLoading" class="group-list">
        <div
          v-for="group in groupOptions"
          :key="group.id"
          class="group-item"
          :class="{ active: selectedGroupId === group.id }"
          @click="selectGroup(group.id)"
        >
          <span class="group-title">{{ group.title }}</span>
          <span v-if="group.id !== UNASSIGNED" class="group-actions" @click.stop>
            <a @click="openGroupEdit(group)">编辑</a>
            <a-popconfirm title="确定删除该分组?" ok-text="是" cancel-text="否" @confirm="deleteGroup(group)">
              <a class="danger-link">删除</a>
            </a-popconfirm>
          </span>
        </div>
      </a-spin>
    </div>

    <div class="panel value-panel">
      <div class="panel-header">
        <h3>{{ currentGroupName }} · 取值</h3>
        <a-button type="primary" size="small" @click="openValueCreate">新增取值</a-button>
      </div>
      <a-table
        size="middle"
        rowKey="id"
        :columns="valueColumns"
        :data-source="values"
        :loading="valueLoading"
        :pagination="false"
      >
        <template #bodyCell="{ record, column }">
          <template v-if="column.key === 'action'">
            <a @click="openValueEdit(record)">编辑</a>
            <a-divider type="vertical" />
            <a-popconfirm title="确定删除该取值?" ok-text="是" cancel-text="否" @confirm="deleteValue(record)">
              <a class="danger-link">删除</a>
            </a-popconfirm>
          </template>
        </template>
      </a-table>
    </div>

    <a-modal
      v-model:visible="groupModal.open"
      :title="groupModal.editing ? '编辑分组' : '新增分组'"
      :destroyOnClose="true"
      @ok="saveGroup"
    >
      <a-input v-model:value="groupModal.title" placeholder="请输入分组名称" maxlength="50" />
    </a-modal>

    <a-modal
      v-model:visible="valueModal.open"
      :title="valueModal.editing ? '编辑取值' : '新增取值'"
      :destroyOnClose="true"
      @ok="saveValue"
    >
      <div class="form-item">
        <span class="form-label">取值名称</span>
        <a-input v-model:value="valueModal.title" placeholder="如：211、QS100、常春藤联盟" maxlength="50" />
      </div>
      <div class="form-item">
        <span class="form-label">所属分组</span>
        <a-select
          v-model:value="valueModal.parent"
          :options="groups.map((item) => ({ label: item.title, value: item.id }))"
          placeholder="可不选"
          allow-clear
          style="width: 100%"
        />
      </div>
    </a-modal>
  </div>
</template>

<style scoped>
.school-label-panel {
  display: flex;
  align-items: flex-start;
  gap: 16px;
}

.panel {
  background: #fff;
  border: 1px solid #eef0f3;
  border-radius: 8px;
  padding: 16px;
}

.group-panel {
  width: 280px;
  flex: none;
}

.value-panel {
  flex: 1;
  min-width: 0;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;

  h3 {
    margin: 0;
    color: #1a1a1a;
    font-size: 16px;
    font-weight: 600;
  }
}

.group-list {
  min-height: 320px;
}

.group-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 9px 10px;
  margin-bottom: 6px;
  border: 1px solid transparent;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    background: #f7faff;
  }

  &.active {
    background: #eaf3ff;
    border-color: #91bdff;
  }
}

.group-title {
  color: #1a1a1a;
  font-size: 14px;
}

.group-actions {
  display: inline-flex;
  gap: 10px;
  font-size: 12px;
}

.danger-link {
  color: #ff4d4f;
}

.form-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 16px 0;
}

.form-label {
  flex: none;
  width: 80px;
  color: #4e5969;
  font-size: 14px;
}
</style>
