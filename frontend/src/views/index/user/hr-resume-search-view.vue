<template>
  <PageCard>
    <PageHeader
      title="全网简历搜索"
      subtitle="输入搜索内容并选择搜索策略，再叠加筛选条件缩小范围"
    >
      <a-tag v-if="hasQuery && form.mode !== 'text' && !semanticAvailable" color="orange">语义匹配暂不可用，当前仅使用文本匹配</a-tag>
    </PageHeader>

    <div class="search-card">
      <div class="section-title">文本 + 相似度搜索<span>关键词覆盖姓名、岗位、技能、院校、工作/项目经历、联系方式等全部字段；留空则按最近更新展示</span></div>
      <a-row :gutter="16">
        <a-col :span="16">
          <a-input
            v-model:value="form.keyword"
            placeholder="输入关键词：技能 / 项目经历 / 姓名 / 院校 / 公司 / 期望岗位 等"
            allow-clear
            @press-enter="handleSearch"
          />
        </a-col>
        <a-col :span="8">
          <a-select v-model:value="form.mode" style="width: 100%">
            <a-select-option value="hybrid">文本 + 语义（推荐）</a-select-option>
            <a-select-option value="text">仅文本匹配（BM25）</a-select-option>
            <a-select-option value="semantic">仅语义匹配（向量）</a-select-option>
          </a-select>
        </a-col>
      </a-row>
      <a-row :gutter="16" class="filter-row">
        <a-col :span="24" class="filter-actions">
          <a-button type="primary" :loading="loading" @click="handleSearch">搜索简历</a-button>
        </a-col>
      </a-row>
    </div>

    <div class="filter-card">
      <div class="section-title">筛选条件<span>独立于搜索内容，单独或叠加使用，对结果进行过滤</span></div>
      <a-row :gutter="16">
        <a-col :span="6">
          <a-input v-model:value="form.expect_jd" placeholder="期望岗位（多个用逗号分隔）" allow-clear @press-enter="handleSearch" />
        </a-col>
        <a-col :span="6">
          <a-input v-model:value="form.intention_city" placeholder="期望城市" allow-clear @press-enter="handleSearch" />
        </a-col>
        <a-col :span="6">
          <a-input v-model:value="form.skill" placeholder="技能关键词" allow-clear @press-enter="handleSearch" />
        </a-col>
        <a-col :span="6">
          <a-select v-model:value="form.expect_salary" placeholder="期望薪资（K/月）" allow-clear style="width: 100%">
            <a-select-option v-for="item in options.salary" :key="item" :value="item">{{ item }}</a-select-option>
          </a-select>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="filter-row">
        <a-col :span="6">
          <a-select v-model:value="form.education" placeholder="学历" allow-clear style="width: 100%">
            <a-select-option v-for="item in options.education" :key="item" :value="item">{{ item }}</a-select-option>
          </a-select>
        </a-col>
        <a-col :span="6">
          <a-input v-model:value="form.school" placeholder="院校" allow-clear @press-enter="handleSearch" />
        </a-col>
        <a-col :span="6">
          <a-select v-model:value="form.sex" placeholder="性别" allow-clear style="width: 100%">
            <a-select-option v-for="item in options.sex" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
        </a-col>
        <a-col :span="6">
          <a-select v-model:value="form.quality_level" placeholder="简历质量" allow-clear style="width: 100%">
            <a-select-option value="高">高质量</a-select-option>
            <a-select-option value="中">中等质量</a-select-option>
            <a-select-option value="低">待优化</a-select-option>
          </a-select>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="filter-row">
        <a-col :span="6">
          <a-select v-model:value="form.job_status" placeholder="求职状态" allow-clear style="width: 100%">
            <a-select-option v-for="item in options.job_status" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="filter-row">
        <a-col :span="16">
          <a-select
            v-model:value="form.label_ids"
            mode="multiple"
            placeholder="技能 / 岗位 / 院校标签（可多选）"
            allow-clear
            style="width: 100%"
            :max-tag-count="3"
          >
            <a-select-opt-group v-for="group in labelGroups" :key="group.label" :label="group.label">
              <a-select-option v-for="label in group.items" :key="label.id" :value="label.id">
                {{ label.title }}
              </a-select-option>
            </a-select-opt-group>
          </a-select>
        </a-col>
        <a-col :span="4">
          <a-select v-model:value="form.label_mode" style="width: 100%">
            <a-select-option value="all">满足全部标签</a-select-option>
            <a-select-option value="any">满足任一标签</a-select-option>
          </a-select>
        </a-col>
        <a-col :span="4" class="filter-actions">
          <a-button @click="resetForm">重置</a-button>
        </a-col>
      </a-row>
    </div>

    <div class="result-card">
      <div class="result-summary">
        共 {{ total }} 份简历{{ hasQuery ? '匹配' : '' }}，{{ hasQuery ? '按匹配度排序，相同匹配度按最近更新排序' : '按最近更新排序' }}
      </div>
      <a-table
        :columns="columns"
        :data-source="results"
        :loading="loading"
        :pagination="false"
        row-key="id"
        :scroll="{ x: 1110 }"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'name'">
            <div class="cell-name">{{ record.name || '未填写姓名' }}</div>
            <div class="cell-sub">{{ record.username || '—' }}</div>
          </template>
          <template v-else-if="column.key === 'expect_jd'">
            <div>{{ record.expect_jd || '—' }}</div>
            <div class="cell-sub">{{ record.expect_salary || '薪资不限' }}</div>
          </template>
          <template v-else-if="column.key === 'education'">
            <div>{{ record.education || '—' }}</div>
            <div class="cell-sub">{{ record.school || '—' }}</div>
          </template>
          <template v-else-if="column.key === 'labels'">
            <a-tag v-for="label in record.label_titles.slice(0, 3)" :key="label" color="blue">{{ label }}</a-tag>
            <span v-if="!record.label_titles.length">—</span>
          </template>
          <template v-else-if="column.key === 'quality'">
            <a-tag :color="qualityColor(record.quality_level)">
              {{ record.quality_level || '未评估' }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'action'">
            <a-button type="link" size="small" @click="openDetail(record)">查看详情</a-button>
          </template>
        </template>
      </a-table>
      <div class="pagination-row">
        <a-pagination
          v-model:current="page"
          v-model:pageSize="pageSize"
          :total="total"
          :show-size-changer="true"
          :page-size-options="['10', '20', '50']"
          @change="loadData"
          @showSizeChange="handleSizeChange"
        />
      </div>
    </div>

    <ResumeDetailView
      v-model:visible="detailVisible"
      :resume="detail"
    >
      <template #headExtra>
        <a-tag :color="qualityColor(detail.quality_level)" v-if="detail">
          {{ detail.quality_level || '未评估' }}（{{ detail.quality_score }}）
        </a-tag>
      </template>
    </ResumeDetailView>
  </PageCard>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { message } from 'ant-design-vue'
import { resumeSearchOptionsApi, searchResumeApi } from '/@/api/index/resumeSearch'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'
import ResumeDetailView from '/@/views/index/components/resume-detail-view.vue'

const loading = ref(false)
const results = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const semanticAvailable = ref(true)
const hasQuery = ref(false)
const detailVisible = ref(false)
const detail = ref<any>(null)

const options = reactive<{ labels: any[]; education: string[]; sex: any[]; salary: string[]; job_status: any[] }>({
  labels: [],
  education: [],
  sex: [],
  salary: [],
  job_status: []
})

const emptyForm = () => ({
  keyword: '',
  expect_jd: '',
  intention_city: '',
  skill: '',
  expect_salary: undefined as string | undefined,
  school: '',
  education: undefined as string | undefined,
  sex: undefined as string | undefined,
  job_status: undefined as string | undefined,
  quality_level: undefined as string | undefined,
  label_ids: [] as number[],
  label_mode: 'all',
  mode: 'hybrid'
})
const form = reactive(emptyForm())

const labelGroups = computed(() => {
  const groups: Record<string, any[]> = { skill: [], label: [], school: [] }
  for (const label of options.labels) {
    if (groups[label.type]) groups[label.type].push(label)
  }
  return [
    { label: '技能标签', items: groups.skill },
    { label: '岗位标签', items: groups.label },
    { label: '院校标签', items: groups.school }
  ].filter((group) => group.items.length)
})

const columns = [
  { title: '候选人', key: 'name', width: 150 },
  { title: '期望岗位', key: 'expect_jd', width: 200 },
  { title: '学历 / 院校', key: 'education', width: 180 },
  { title: '期望城市', dataIndex: 'intention_city', key: 'intention_city', width: 130 },
  { title: '技能标签', key: 'labels', width: 240 },
  { title: '简历质量', key: 'quality', width: 110 },
  { title: '操作', key: 'action', width: 100, fixed: 'right' }
]

function qualityColor(level: string) {
  if (level === '高') return 'green'
  if (level === '中') return 'blue'
  if (level === '低') return 'orange'
  return 'default'
}

async function loadOptions() {
  try {
    const res = await resumeSearchOptionsApi()
    if (res && res.code === 0 && res.data) {
      options.labels = res.data.labels || []
      options.education = res.data.education || []
      options.sex = res.data.sex || []
      options.salary = res.data.salary || []
      options.job_status = res.data.job_status || []
    }
  } catch (e) {
    // 筛选项加载失败不阻塞主搜索
  }
}

async function loadData() {
  loading.value = true
  try {
    const res = await searchResumeApi({ ...form, page: page.value, page_size: pageSize.value })
    if (res && res.code === 0) {
      results.value = res.data?.list || []
      total.value = res.data?.total || 0
      hasQuery.value = res.data?.has_query === true
      semanticAvailable.value = res.data?.semantic_available !== false
    } else {
      message.warn(res?.msg || '搜索失败')
    }
  } catch (e) {
    message.error('搜索失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  loadData()
}

function handleSizeChange(_current: number, size: number) {
  pageSize.value = size
  page.value = 1
  loadData()
}

function resetForm() {
  Object.assign(form, emptyForm())
  handleSearch()
}

function openDetail(record: any) {
  detail.value = record
  detailVisible.value = true
}

onMounted(() => {
  loadOptions()
  loadData()
})
</script>

<style scoped lang="less">
.search-card,
.filter-card,
.result-card {
  margin-bottom: 16px;
  padding: 16px;
  background: #fafbfc;
  border-radius: 8px;
}

.section-title {
  margin-bottom: 16px;
  padding-left: 10px;
  border-left: 3px solid #1677ff;
  font-weight: 600;
  color: #1f3359;

  span {
    margin-left: 8px;
    color: #8c8c8c;
    font-size: 12px;
    font-weight: 400;
  }
}

.filter-row {
  margin-top: 16px;
}

.filter-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.result-summary {
  margin-bottom: 12px;
  color: #595959;
  font-size: 13px;
}

.cell-name {
  font-weight: 500;
}

.cell-sub {
  color: #8c8c8c;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pagination-row {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}
</style>
