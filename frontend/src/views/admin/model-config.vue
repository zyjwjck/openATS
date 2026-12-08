<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { message, Modal } from 'ant-design-vue'
import * as modelApi from '/@/api/admin/model_config'

const MODEL_TYPES = [
  { value: 'llm', label: 'LLM 大语言模型' },
  { value: 'ocr', label: 'OCR 文字识别' },
  { value: 'text2image', label: '文生图' },
  { value: 'embedding', label: 'Embedding 向量化' },
  { value: 'rerank', label: 'Rerank 重排序' },
]
const typeLabel = (v) => MODEL_TYPES.find(t => t.value === v)?.label || v

// 服务商预设：按模型类型给出合适的预设
const PRESETS = {
  llm: [
    { label: 'OpenAI', provider: 'openai', base_url: 'https://api.openai.com/v1', model: 'gpt-4o-mini' },
    { label: 'DeepSeek', provider: 'deepseek', base_url: 'https://api.deepseek.com/v1', model: 'deepseek-chat' },
    { label: '智谱 GLM', provider: 'zhipu', base_url: 'https://open.bigmodel.cn/api/paas/v4', model: 'glm-4-flash' },
    { label: '通义千问', provider: 'dashscope', base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1', model: 'qwen-plus' },
    { label: 'Ollama(本地)', provider: 'ollama', base_url: 'http://localhost:11434/v1', model: 'llama3.2' },
    { label: 'SiliconFlow', provider: 'siliconflow', base_url: 'https://api.siliconflow.cn/v1', model: 'Qwen/Qwen2.5-7B-Instruct' },
  ],
  ocr: [
    { label: 'SiliconFlow-OCR', provider: 'siliconflow', base_url: 'https://api.siliconflow.cn/v1', model: 'deepseek-ai/DeepSeek-OCR' },
    { label: '自定义', provider: 'custom', base_url: '', model: '' },
  ],
  text2image: [
    { label: 'SiliconFlow-文生图', provider: 'siliconflow', base_url: 'https://api.siliconflow.cn/v1', model: 'black-forest-labs/FLUX.1-schnell' },
    { label: 'OpenAI-文生图', provider: 'openai', base_url: 'https://api.openai.com/v1', model: 'dall-e-3' },
  ],
  embedding: [
    { label: 'SiliconFlow-向量', provider: 'siliconflow', base_url: 'https://api.siliconflow.cn/v1', model: 'BAAI/bge-m3' },
    { label: 'OpenAI-向量', provider: 'openai', base_url: 'https://api.openai.com/v1', model: 'text-embedding-3-small' },
  ],
  rerank: [
    { label: 'SiliconFlow-Rerank', provider: 'siliconflow', base_url: 'https://api.siliconflow.cn/v1', model: 'BAAI/bge-reranker-v2-m3' },
    { label: '自定义', provider: 'custom', base_url: '', model: '' },
  ],
}

const loading = ref(false)
const list = ref<any[]>([])
const activeType = ref('all')
const modalVisible = ref(false)
const editingId = ref(null)
const saving = ref(false)
const formRef = ref()

const emptyForm = () => ({
  name: '', provider: 'custom', model_type: 'llm', api_key: '', base_url: 'https://api.openai.com/v1',
  model: 'gpt-4o-mini', supports_vision: false, timeout: 120, temperature: 0.3,
  enabled: true, is_default: false, remark: '',
})
const form = reactive(emptyForm())

const columns = [
  { title: 'ID', dataIndex: 'id', width: 60 },
  { title: '配置名称', dataIndex: 'name', width: 150 },
  {
    title: '模型类型', dataIndex: 'model_type', width: 150,
    customRender: ({ text }) => typeLabel(text),
  },
  { title: '服务商', dataIndex: 'provider', width: 110 },
  { title: '模型', dataIndex: 'model', width: 180 },
  {
    title: '视觉', dataIndex: 'supports_vision', width: 70,
    customRender: ({ text }) => text ? '支持' : '-',
  },
  {
    title: '默认', dataIndex: 'is_default', width: 70,
    customRender: ({ text }) => text ? '是' : '-',
  },
  {
    title: '状态', dataIndex: 'enabled', width: 80,
    customRender: ({ text }) => text ? '启用' : '停用',
  },
  { title: '更新时间', dataIndex: 'update_time', width: 160 },
  { title: '操作', key: 'action', width: 140 },
]

const loadList = async () => {
  loading.value = true
  try {
    const params: any = {}
    if (activeType.value !== 'all') params.model_type = activeType.value
    const res = await modelApi.listApi(params)
    list.value = res.data || []
  } catch (e) {
    message.warn('加载失败')
  } finally {
    loading.value = false
  }
}

const openCreate = (type?) => {
  editingId.value = null
  Object.assign(form, emptyForm())
  if (type && type !== 'all') form.model_type = type
  applyFirstPreset()
  modalVisible.value = true
}

const openEdit = (row) => {
  editingId.value = row.id
  Object.assign(form, {
    name: row.name || '', provider: row.provider || 'custom', model_type: row.model_type || 'llm',
    api_key: row.api_key || '', base_url: row.base_url || '', model: row.model || '',
    supports_vision: !!row.supports_vision, timeout: row.timeout || 120,
    temperature: row.temperature ?? 0.3, enabled: !!row.enabled,
    is_default: !!row.is_default, remark: row.remark || '',
  })
  modalVisible.value = true
}

const currentPresets = computed(() => PRESETS[form.model_type] || PRESETS.llm)
const applyFirstPreset = () => {
  const p = currentPresets.value[0]
  if (p) applyPreset(p)
}
const applyPreset = (p) => {
  form.provider = p.provider
  form.base_url = p.base_url
  form.model = p.model
}

const onTypeChange = () => {
  // 切换类型时重置为该类型首个预设
  applyFirstPreset()
}

const handleSave = async () => {
  if (!form.model) {
    message.warn('请填写模型名称或选择服务商预设')
    return
  }
  saving.value = true
  try {
    const payload = { ...form }
    if (editingId.value) {
      await modelApi.updateApi({ id: editingId.value }, payload)
      message.success('更新成功')
    } else {
      await modelApi.createApi(payload)
      message.success('新增成功')
    }
    modalVisible.value = false
    await loadList()
  } catch (e) {
    message.warn('保存失败')
  } finally {
    saving.value = false
  }
}

const handleDelete = (row) => {
  Modal.confirm({
    title: `确定删除配置「${row.name || row.model}」?`,
    okText: '是', cancelText: '否',
    onOk: async () => {
      await modelApi.deleteApi({ id: row.id })
      message.success('已删除')
      loadList()
    },
  })
}

onMounted(loadList)
</script>

<template>
  <div class="model-config-page">
    <a-spin :spinning="loading">
      <div class="page-head">
        <div>
          <div class="page-title">模型配置</div>
          <div class="page-desc">统一管理 LLM / OCR / 文生图 / Embedding / Rerank 等 AI 模型，可配置多个服务商，按类型取默认或启用项</div>
        </div>
        <a-button type="primary" @click="openCreate()">新增配置</a-button>
      </div>

      <div class="type-tabs">
        <a-radio-group v-model:value="activeType" @change="loadList">
          <a-radio-button value="all">全部</a-radio-button>
          <a-radio-button v-for="t in MODEL_TYPES" :key="t.value" :value="t.value">{{ t.label }}</a-radio-button>
        </a-radio-group>
      </div>

      <a-table :columns="columns" :data-source="list" row-key="id" :pagination="false" size="middle">
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-button type="link" size="small" @click="openEdit(record)">编辑</a-button>
            <a-popconfirm title="确定删除?" ok-text="是" cancel-text="否" @confirm="handleDelete(record)">
              <a-button type="link" size="small" danger>删除</a-button>
            </a-popconfirm>
          </template>
        </template>
      </a-table>
      <div v-if="list.length === 0" class="empty-tip">该类型下暂无配置，点「新增配置」添加</div>
    </a-spin>

    <a-modal
      v-model:visible="modalVisible"
      :title="editingId ? '编辑模型配置' : '新增模型配置'"
      :footer="null"
      :width="900"
      :bodyStyle="{ padding: '16px 20px 20px' }"
    >
      <a-form :model="form" layout="vertical" ref="formRef">
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="配置名称">
              <a-input v-model:value="form.name" placeholder="如：主力对话模型 / OCR 识别" />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="模型类型">
              <a-select v-model:value="form.model_type" :options="MODEL_TYPES" @change="onTypeChange" />
            </a-form-item>
          </a-col>
        </a-row>

        <a-form-item label="服务商预设">
          <div class="preset-row">
            <a-button
              v-for="p in currentPresets"
              :key="p.label"
              size="small"
              :type="form.provider === p.provider ? 'primary' : 'default'"
              @click="applyPreset(p)"
            >{{ p.label }}</a-button>
          </div>
        </a-form-item>

        <a-form-item label="API Key">
          <a-input-password v-model:value="form.api_key" placeholder="Ollama 本地可填 ollama 占位；留空保存表示保留原 Key" autocomplete="off" />
        </a-form-item>

        <a-row :gutter="16">
          <a-col :span="16">
            <a-form-item label="接口地址 (Base URL)">
              <a-input v-model:value="form.base_url" placeholder="https://api.openai.com/v1" />
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="模型名称">
              <a-input v-model:value="form.model" placeholder="gpt-4o-mini" />
            </a-form-item>
          </a-col>
        </a-row>

        <a-row :gutter="16">
          <a-col :span="8">
            <a-form-item label="超时（秒）">
              <a-input-number v-model:value="form.timeout" :min="10" :max="600" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="temperature" v-if="form.model_type === 'llm'">
              <a-input-number v-model:value="form.temperature" :min="0" :max="2" :step="0.1" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="支持视觉" v-if="form.model_type === 'llm'">
              <a-switch v-model:checked="form.supports_vision" checked-children="是" un-checked-children="否" />
            </a-form-item>
          </a-col>
        </a-row>

        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="设为该类型默认">
              <a-switch v-model:checked="form.is_default" />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="启用">
              <a-switch v-model:checked="form.enabled" checked-children="启用" un-checked-children="停用" />
            </a-form-item>
          </a-col>
        </a-row>

        <a-form-item label="备注">
          <a-input v-model:value="form.remark" placeholder="可选" />
        </a-form-item>

        <div class="form-actions">
          <a-button @click="modalVisible = false">取消</a-button>
          <a-button type="primary" :loading="saving" @click="handleSave">保存</a-button>
        </div>
      </a-form>
    </a-modal>
  </div>
</template>

<style scoped lang="less">
.model-config-page { padding: 8px 4px; }
.page-head {
  display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 16px;
}
.page-title { font-size: 22px; font-weight: 600; color: #152844; }
.page-desc { color: #8a97a8; font-size: 13px; margin-top: 6px; }
.type-tabs { margin-bottom: 14px; }
.preset-row { display: flex; gap: 8px; flex-wrap: wrap; }
.form-actions { display: flex; justify-content: flex-end; gap: 10px; }
.empty-tip { text-align: center; color: #a1adc5; padding: 30px; font-size: 13px; }
</style>
