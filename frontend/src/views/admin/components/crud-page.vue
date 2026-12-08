<script setup lang="ts">
import { computed, onMounted, reactive, ref, type PropType } from 'vue'
import { message } from 'ant-design-vue'
import { BASE_URL } from '/@/store/constants'

interface Column {
  title: string
  dataIndex: string
  width?: number
  render?: 'image' | 'status' | 'ellipsis' | 'date'
  options?: Record<string, string>
}
interface Field {
  label: string
  name: string
  type?: 'text' | 'textarea' | 'number' | 'select' | 'tags' | 'password' | 'file'
  options?: { label: string; value: any }[]
  optionsApi?: (params: any) => Promise<any>
  optionLabel?: string
  required?: boolean
  placeholder?: string
}
interface Filter {
  label: string
  name: string
  type?: 'text' | 'select'
  options?: { label: string; value: any }[]
  optionsApi?: (params: any) => Promise<any>
  optionLabel?: string
  optionValue?: string
  placeholder?: string
  width?: number
}
interface Api {
  list: (params: any) => Promise<any>
  create?: (data: any) => Promise<any>
  update?: (params: any, data: any) => Promise<any>
  remove?: (params: any) => Promise<any>
}
const props = defineProps({
  title: { type: String, required: true },
  api: { type: Object as PropType<Api>, required: true },
  columns: { type: Array as PropType<Column[]>, required: true },
  fields: { type: Array as PropType<Field[]>, default: () => [] },
  searchable: { type: Boolean, default: true },
  readOnly: { type: Boolean, default: false },
  // 启用后操作列显示"查看"按钮，点击抛出 view 事件（用于只读详情）
  viewable: { type: Boolean, default: false },
  // 启用后选中行时顶部显示"改密码"按钮，点击抛出 changePwd 事件
  showChangePwd: { type: Boolean, default: false },
  grid: { type: Boolean, default: false },
  // 列表请求的固定参数（如按类型区分标签/状态）
  listParams: { type: Object as PropType<Record<string, any>>, default: () => ({}) },
  // 新增时的默认提交值（如默认 type='tag'）
  defaultValues: { type: Object as PropType<Record<string, any>>, default: () => ({}) },
  // 操作列宽度（列内容较多时可调大）
  actionWidth: { type: Number, default: 150 },
  // 顶部筛选条件（下拉/文本），会作为查询参数传给 api.list
  filters: { type: Array as PropType<Filter[]>, default: () => [] },
})

const emit = defineEmits(['view', 'changePwd'])

const rows = ref<any[]>([])
const loading = ref(false)
const keyword = ref('')
const selectedKeys = ref<any[]>([])
const modalOpen = ref(false)
const editing = ref(false)
const submitting = ref(false)
const form = reactive<Record<string, any>>({})
const filterForm = reactive<Record<string, any>>({})
const optionMap = reactive<Record<string, { label: string; value: any }[]>>({})
const filterOptionMap = reactive<Record<string, { label: string; value: any }[]>>({})
const pageSize = 10

const editable = computed(() => !props.readOnly && !!props.api.create)
const tableColumns = computed<any[]>(() => {
  const list: any[] = props.columns.map((c) => ({
    title: c.title,
    dataIndex: c.dataIndex,
    key: c.dataIndex,
    width: c.width,
    render: c.render,
    options: c.options,
    ellipsis: c.render === 'ellipsis',
  }))
  if (editable.value || props.viewable) {
    list.push({ title: '操作', dataIndex: '__action', key: '__action', width: props.actionWidth, align: 'center', fixed: 'right' })
  }
  return list
})

const imgUrl = (path: string) => {
  if (!path) return ''
  if (/^https?:\/\//.test(path)) return path
  const p = path.startsWith('/') ? path : '/upload/' + path
  return BASE_URL + p
}

// 栅格布局下，文本域/文件占满整行，其余占半行（可用 field.span 覆盖）
const fieldSpan = (f: any) => {
  if (f.span !== undefined) return f.span
  return f.type === 'textarea' || f.type === 'file' ? 24 : 12
}

const load = async () => {
  loading.value = true
  try {
    const params: Record<string, any> = { ...(props.listParams || {}) }
    if (props.searchable !== false) params.keyword = keyword.value
    Object.keys(filterForm).forEach((k) => {
      const v = filterForm[k]
      if (v !== undefined && v !== null && v !== '') params[k] = v
    })
    const res = await props.api.list(params)
    rows.value = Array.isArray(res?.data) ? res.data : []
    // tags 字段：把已有记录中出现过的值合并进选项，保证新增过的值下次可选
    for (const f of props.fields || []) {
      if (f.type !== 'tags') continue
      const preset = optionMap[f.name] || f.options || []
      const seen = new Set(preset.map((o: any) => String(o.value)))
      const extra: { label: string; value: any }[] = []
      for (const row of rows.value) {
        const v = row[f.name]
        if (v === undefined || v === null || v === '') continue
        const vals = Array.isArray(v) ? v : [v]
        for (const val of vals) {
          const s = String(val)
          if (!seen.has(s)) { seen.add(s); extra.push({ label: s, value: s }) }
        }
      }
      if (extra.length) optionMap[f.name] = [...preset, ...extra]
    }
  } catch (err: any) {
    rows.value = []
    message.warn(err?.msg || '加载失败')
  } finally {
    loading.value = false
  }
}

const loadOptions = async () => {
  for (const f of props.fields || []) {
    if (f.options) {
      optionMap[f.name] = f.options
    } else if (f.optionsApi) {
      try {
        const res = await f.optionsApi({})
        optionMap[f.name] = (res?.data || []).map((item: any) => ({
          label: item[f.optionLabel || 'title'] ?? item.id,
          value: item.id,
        }))
      } catch {
        optionMap[f.name] = []
      }
    }
  }
}

const loadFilterOptions = async () => {
  for (const f of props.filters || []) {
    if (f.options) {
      filterOptionMap[f.name] = f.options
    } else if (f.optionsApi) {
      try {
        const res = await f.optionsApi({})
        filterOptionMap[f.name] = (res?.data || []).map((item: any) => ({
          label: item[f.optionLabel || 'title'] ?? item.id,
          value: item[f.optionValue || 'id'],
        }))
      } catch {
        filterOptionMap[f.name] = []
      }
    }
  }
}

const resetFilters = () => {
  Object.keys(filterForm).forEach((k) => delete filterForm[k])
  keyword.value = ''
  load()
}

onMounted(() => {
  loadOptions()
  loadFilterOptions()
  load()
})

const resetForm = () => {
  Object.keys(form).forEach((k) => delete form[k])
}
const openAdd = () => {
  resetForm()
  // 新增时回填默认值（如当前 Tab 的归属板块），tags 字段需要数组形式
  for (const [key, value] of Object.entries(props.defaultValues || {})) {
    const field = (props.fields || []).find((f) => f.name === key)
    form[key] = field?.type === 'tags' ? [value] : value
  }
  editing.value = false
  modalOpen.value = true
}
const openEdit = (record: any) => {
  resetForm()
  for (const f of props.fields || []) {
    if (f.type === 'password') continue
    if (record[f.name] !== undefined && record[f.name] !== null) {
      // tags 下拉需要数组值，编辑时把已存的字符串转成数组回填
      if (f.type === 'tags') {
        form[f.name] = Array.isArray(record[f.name]) ? record[f.name] : [record[f.name]]
      } else {
        form[f.name] = record[f.name]
      }
    }
  }
  form.__id = record.id
  editing.value = true
  modalOpen.value = true
}
const onFileChange = (name: string, e: Event) => {
  const input = e.target as HTMLInputElement
  form[name] = input.files?.[0]
}
const onSelect = (keys: any[]) => {
  selectedKeys.value = keys
}

const submit = async () => {
  const data: Record<string, any> = {}
  if (!editing.value) Object.assign(data, props.defaultValues || {})
  for (const f of props.fields || []) {
    const value = form[f.name]
    if (!editing.value && f.required && (value === undefined || value === '' || value === null)) {
      message.warn(`请填写${f.label}`)
      return
    }
    if (value !== undefined && value !== '' && value !== null) {
      // tags 下拉返回数组，归属模式为单值：取最后一个输入/选择的值存为字符串
      if (f.type === 'tags') {
        const arr = Array.isArray(value) ? value : [value]
        const last = arr[arr.length - 1]
        if (last !== undefined && last !== '') data[f.name] = String(last)
      } else {
        data[f.name] = value
      }
    }
  }
  if (editing.value && !props.api.update) return
  if (!editing.value && !props.api.create) return
  submitting.value = true
  try {
    if (editing.value) {
      await props.api.update!({ id: form.__id }, data)
    } else {
      await props.api.create!(data)
    }
    message.success('保存成功')
    modalOpen.value = false
    await load()
  } catch (err: any) {
    message.warn(err?.msg || '保存失败')
  } finally {
    submitting.value = false
  }
}

const remove = async (ids: string) => {
  if (!props.api.remove) return
  try {
    await props.api.remove({ ids })
    message.success('删除成功')
    selectedKeys.value = []
    await load()
  } catch (err: any) {
    message.warn(err?.msg || '删除失败')
  }
}

const formatDate = (value: any) => {
  if (value === undefined || value === null || value === '') return '--'
  const matched = String(value).match(/^\d{4}-\d{2}-\d{2}/)
  return matched ? matched[0] : value
}

const cellText = (column: any, record: any) => {
  const value = record[column.dataIndex]
  if (value === undefined || value === null || value === '') return '--'
  if (Array.isArray(value)) return value.length ? value.join('、') : '--'
  if (column.render === 'date') return formatDate(value)
  if (column.render === 'ellipsis') return String(value).length > 40 ? String(value).slice(0, 40) + '...' : value
  return value
}
</script>

<template>
  <div class="crud-page">
    <div class="crud-header">
      <div>
        <h2>{{ title }}</h2>
        <span class="sub">共 {{ rows.length }} 条记录</span>
      </div>
      <div class="crud-actions">
        <slot name="actions" />
        <a-button v-if="showChangePwd && selectedKeys.length > 0" @click="emit('changePwd', selectedKeys[0])">改密码</a-button>
        <a-input
          v-if="searchable !== false"
          v-model:value="keyword"
          allow-clear
          placeholder="输入关键词搜索"
          style="width: 220px"
          @pressEnter="load"
        />
        <a-button v-if="searchable !== false" @click="load">搜索</a-button>
        <a-button v-if="editable" type="primary" @click="openAdd">新增</a-button>
        <a-popconfirm
          v-if="editable && api.remove"
          title="确定删除选中项?"
          ok-text="是"
          cancel-text="否"
          @confirm="remove(selectedKeys.join(','))"
        >
          <a-button danger :disabled="selectedKeys.length === 0">批量删除</a-button>
        </a-popconfirm>
      </div>
    </div>

    <div v-if="filters && filters.length" class="filter-bar">
      <template v-for="f in filters" :key="f.name">
        <a-select
          v-if="f.type !== 'text'"
          v-model:value="filterForm[f.name]"
          :options="filterOptionMap[f.name] || []"
          :placeholder="f.placeholder || `请选择${f.label}`"
          :style="{ width: (f.width || 160) + 'px' }"
          allow-clear
          show-search
          option-filter-prop="label"
        />
        <a-input
          v-else
          v-model:value="filterForm[f.name]"
          :placeholder="f.placeholder || `请输入${f.label}`"
          :style="{ width: (f.width || 160) + 'px' }"
          allow-clear
          @pressEnter="load"
        />
      </template>
      <a-button type="primary" @click="load">筛选</a-button>
      <a-button @click="resetFilters">重置</a-button>
    </div>

    <a-table
      :columns="tableColumns"
      :data-source="rows"
      :loading="loading"
      row-key="id"
      size="middle"
      :scroll="{ x: 'max-content' }"
      :pagination="{ pageSize, showSizeChanger: false, showTotal: (total: number) => `共 ${total} 条` }"
      :row-selection="editable && api.remove ? { selectedRowKeys: selectedKeys, onChange: onSelect } : undefined"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.dataIndex === '__action'">
          <a v-if="viewable" @click="emit('view', record)">查看</a>
          <a-divider v-if="viewable && editable" type="vertical" />
          <a v-if="editable" @click="openEdit(record)">编辑</a>
          <template v-if="$slots.rowAction">
            <a-divider type="vertical" />
            <slot name="rowAction" :record="record" />
          </template>
          <template v-if="editable && api.remove">
            <a-divider type="vertical" />
            <a-popconfirm title="确定删除?" ok-text="是" cancel-text="否" @confirm="remove(String(record.id))">
              <a class="danger-link">删除</a>
            </a-popconfirm>
          </template>
        </template>
        <template v-else-if="column.render === 'image'">
          <img
            v-if="record[column.dataIndex]"
            :src="imgUrl(record[column.dataIndex])"
            class="cell-img"
            :alt="column.title || '图片'"
          />
          <span v-else>--</span>
        </template>
        <template v-else-if="column.render === 'status'">
          <a-tag :color="String(record[column.dataIndex]) === '1' ? 'default' : 'green'">
            {{ column.options?.[String(record[column.dataIndex])] || cellText(column, record) }}
          </a-tag>
        </template>
        <template v-else>{{ cellText(column, record) }}</template>
      </template>
    </a-table>

    <a-modal
      v-model:visible="modalOpen"
      :title="(editing ? '编辑' : '新增') + title"
      :width="grid ? 960 : 760"
      :confirm-loading="submitting"
      ok-text="保存"
      cancel-text="取消"
      @ok="submit"
    >
      <a-form
        :layout="grid ? 'horizontal' : 'vertical'"
        :label-col="grid ? { style: { width: '96px' } } : undefined"
      >
        <a-row :gutter="grid ? 20 : 0">
          <a-col v-for="f in fields || []" :key="f.name" :span="grid ? fieldSpan(f) : 24">
            <a-form-item :label="f.label" :required="f.required">
              <a-input
                v-if="!f.type || f.type === 'text'"
                v-model:value="form[f.name]"
                :placeholder="f.placeholder || `请输入${f.label}`"
              />
              <a-input
                v-else-if="f.type === 'password'"
                v-model:value="form[f.name]"
                type="password"
                :placeholder="f.placeholder || `请输入${f.label}`"
              />
              <a-textarea
                v-else-if="f.type === 'textarea'"
                v-model:value="form[f.name]"
                :rows="f.rows || 3"
                :style="{ resize: 'vertical', minHeight: (f.rows || 3) * 22 + 'px' }"
                :placeholder="f.placeholder || `请输入${f.label}`"
              />
              <a-input-number v-else-if="f.type === 'number'" v-model:value="form[f.name]" style="width: 100%" />
              <a-select
                v-else-if="f.type === 'select'"
                v-model:value="form[f.name]"
                :options="optionMap[f.name] || []"
                allow-clear
                show-search
                option-filter-prop="label"
                :placeholder="f.placeholder || `请选择${f.label}`"
              />
              <a-select
                v-else-if="f.type === 'tags'"
                v-model:value="form[f.name]"
                mode="tags"
                :options="optionMap[f.name] || []"
                :placeholder="f.placeholder || `可选择或输入新的${f.label}`"
              />
              <a-date-picker
                v-else-if="f.type === 'datetime'"
                v-model:value="form[f.name]"
                show-time
                style="width: 100%"
                :placeholder="f.placeholder || `选择${f.label}`"
              />
              <a-switch
                v-else-if="f.type === 'switch'"
                v-model:checked="form[f.name]"
                :checked-value="true"
                :unchecked-value="false"
              />
              <input v-else-if="f.type === 'file'" type="file" accept="image/*" @change="onFileChange(f.name, $event)" />
            </a-form-item>
          </a-col>
        </a-row>
      </a-form>
    </a-modal>
  </div>
</template>

<style scoped>
.crud-page {
  padding: 0;
  :deep(.ant-table-thead > tr > th) {
    background: #fafbfc;
    color: #1a1a1a;
    font-weight: 600;
    border-bottom: 1px solid #eef0f3;
  }
  :deep(.ant-table-tbody > tr:hover > td) {
    background: #f5f9ff;
  }
  :deep(.ant-table) {
    border-radius: 8px;
    overflow: hidden;
  }
  :deep(.ant-table-wrapper) {
    margin-top: 4px;
  }
  :deep(.ant-btn) {
    border-radius: 6px;
  }
  :deep(.ant-btn-primary) {
    background: #1772f6;
    border-color: #1772f6;
    box-shadow: none;
    &:hover {
      background: #0f63e0;
      border-color: #0f63e0;
    }
  }
}
.crud-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
}
h2 {
  display: inline;
  margin: 0 12px 0 0;
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}
.sub {
  font-size: 13px;
  color: #6f6f6f;
}
.crud-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.filter-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px 14px;
  margin-bottom: 12px;
  background: #fafbfc;
  border: 1px solid #eef0f3;
  border-radius: 8px;
}
.cell-img {
  width: 56px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
}
.danger-link {
  color: #ff4d4f;
}
</style>
