<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import CrudPage from './components/crud-page.vue'
import * as promptApi from '/@/api/admin/prompt_config'

const dimensionOptions = [
  { label: '匹配度', value: 'match' },
  { label: '优势', value: 'strength' },
  { label: '劣势', value: 'weakness' },
  { label: '风险点', value: 'risk' },
  { label: '汇总分析', value: 'summary' },
  { label: 'STAR-情境(S)', value: 'star_situation' },
  { label: 'STAR-任务(T)', value: 'star_task' },
  { label: 'STAR-行动(A)', value: 'star_action' },
  { label: 'STAR-结果(R)', value: 'star_result' },
  { label: 'STAR-综合评估', value: 'star_summary' },
  { label: 'AI岗位匹配', value: 'ai_jd_match' },
]

const dimensionLabel: Record<string, string> = {
  match: '匹配度', strength: '优势', weakness: '劣势', risk: '风险点', summary: '汇总分析',
  star_situation: 'STAR-情境(S)', star_task: 'STAR-任务(T)', star_action: 'STAR-行动(A)',
  star_result: 'STAR-结果(R)', star_summary: 'STAR-综合评估', ai_jd_match: 'AI岗位匹配',
}

// 归属模式：预设常用值，用户也可在表单中直接输入新值
const sceneOptions = [
  { label: '人岗匹配', value: '人岗匹配' },
  { label: '简历质量评估', value: '简历质量评估' },
  { label: 'AI岗位搜索', value: 'AI岗位搜索' },
]

const ALL_SCENE = '__all__'
const scenes = ref<string[]>([])
const activeScene = ref<string>(ALL_SCENE)
const crudKey = ref(0)

const tabItems = computed(() => [
  { key: ALL_SCENE, label: '全部' },
  ...scenes.value.map((scene) => ({ key: scene, label: scene })),
])

const listParams = computed(() =>
  activeScene.value === ALL_SCENE ? {} : { scene: activeScene.value }
)
const defaultValues = computed(() =>
  activeScene.value === ALL_SCENE ? {} : { scene: activeScene.value }
)

onMounted(async () => {
  try {
    const res = await promptApi.listApi({})
    const found = new Set<string>()
    ;(res?.data || []).forEach((row: any) => {
      if (row.scene) found.add(String(row.scene))
    })
    scenes.value = sceneOptions
      .map((o) => o.value)
      .filter((value) => found.has(value))
      .concat([...found].filter((value) => !sceneOptions.some((o) => o.value === value)))
  } catch {
    scenes.value = sceneOptions.map((o) => o.value)
  }
})

// 在新增/编辑后重载板块列表，发现用户新建的板块
const apiWithRefresh = {
  list: promptApi.listApi,
  create: async (data: any) => {
    const res = await promptApi.createApi(data)
    await loadScenes()
    return res
  },
  update: promptApi.updateApi,
  remove: async (params: any) => {
    const res = await promptApi.deleteApi(params)
    await loadScenes()
    return res
  },
}

async function loadScenes() {
  try {
    const res = await promptApi.listApi({})
    const found = new Set<string>()
    ;(res?.data || []).forEach((row: any) => {
      if (row.scene) found.add(String(row.scene))
    })
    scenes.value = sceneOptions
      .map((o) => o.value)
      .filter((value) => found.has(value))
      .concat([...found].filter((value) => !sceneOptions.some((o) => o.value === value)))
    if (activeScene.value !== ALL_SCENE && !found.has(activeScene.value)) {
      activeScene.value = ALL_SCENE
    }
  } catch {
    // 板块列表刷新失败不阻塞当前操作
  }
}

watch(activeScene, () => { crudKey.value += 1 })

const columns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '提示词名称', dataIndex: 'name', width: 180 },
  {
    title: '归属模式',
    dataIndex: 'scene',
    width: 130,
    render: 'status',
    options: Object.fromEntries(sceneOptions.map(o => [o.value, o.label])),
  },
  {
    title: '维度',
    dataIndex: 'dimension',
    width: 120,
    render: 'status',
    options: dimensionLabel,
  },
  { title: '提示词内容', dataIndex: 'content', render: 'ellipsis', width: 320 },
  {
    title: '启用',
    dataIndex: 'enabled',
    width: 90,
    render: 'status',
    options: { 'True': '启用', 'False': '停用', 'true': '启用', 'false': '停用' },
  },
  { title: '更新时间', dataIndex: 'update_time', width: 170 },
]

const fields: any[] = [
  { label: '提示词名称', name: 'name', required: true, placeholder: '如：匹配度评分提示词' },
  {
    label: '归属模式',
    name: 'scene',
    type: 'tags',
    required: true,
    options: sceneOptions,
    placeholder: '可选择或直接输入新的归属模式，如：AI岗位搜索',
  },
  {
    label: '分析维度',
    name: 'dimension',
    type: 'select',
    required: true,
    options: dimensionOptions,
  },
  {
    label: '提示词内容',
    name: 'content',
    type: 'textarea',
    required: true,
    rows: 12,
    placeholder: '人岗匹配：{jd_text} 岗位、{resume_text} 简历、{dimensions_text} 四维结果；STAR评估：{resume_text}、{dimensions_text}；AI岗位搜索：{resume_text} 简历、{jds_text} 岗位列表（需输出 JSON 数组，含 index/score/reason）',
    span: 24,
  },
  {
    label: '是否启用',
    name: 'enabled',
    type: 'select',
    options: [{ label: '启用', value: 'true' }, { label: '停用', value: 'false' }],
  },
]
</script>

<template>
  <div class="prompt-config">
    <div class="scene-tabs">
      <span class="scene-tabs-title">主题板块</span>
      <a-radio-group v-model:value="activeScene" button-style="solid" size="small">
        <a-radio-button v-for="tab in tabItems" :key="tab.key" :value="tab.key">
          {{ tab.label }}
        </a-radio-button>
      </a-radio-group>
    </div>
    <CrudPage
      :key="crudKey"
      title="提示词配置"
      :api="apiWithRefresh"
      :columns="columns"
      :fields="fields"
      :grid="true"
      :list-params="listParams"
      :default-values="defaultValues"
    />
  </div>
</template>

<style scoped>
.prompt-config {
  display: flex;
  flex-direction: column;
}
.scene-tabs {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}
.scene-tabs-title {
  font-size: 16px;
  font-weight: 600;
  color: #152844;
}
</style>
