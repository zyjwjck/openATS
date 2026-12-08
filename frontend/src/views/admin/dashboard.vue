<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { message } from 'ant-design-vue'
import { dashboardCountApi } from '/@/api/admin/dashboard'
import {
  TeamOutlined, SolutionOutlined, BankOutlined, SendOutlined,
  FileTextOutlined, RadarChartOutlined, MessageOutlined, TagsOutlined,
  RiseOutlined, FallOutlined,
} from '@ant-design/icons-vue'

const data = ref<Record<string, any>>({})
const loading = ref(false)

const statCards = computed(() => [
  { key: 'userCount', label: '用户总数', color: '#1772f6', icon: TeamOutlined, tip: `管理员 ${data.value.adminCount ?? 0} · HR ${data.value.hrCount ?? 0}` },
  { key: 'jdCount', label: '岗位总数', color: '#52c41a', icon: SolutionOutlined, tip: `上架 ${data.value.jdOnline ?? 0} · 下架 ${data.value.jdOffline ?? 0}` },
  { key: 'companyCount', label: '公司总数', color: '#722ed1', icon: BankOutlined, tip: '已入驻企业' },
  { key: 'submitCount', label: '投递记录', color: '#fa8c16', icon: SendOutlined, tip: `简历 ${data.value.resumeCount ?? 0} 份` },
  { key: 'matchCount', label: '人岗匹配分析', color: '#13c2c2', icon: RadarChartOutlined, tip: `已完成 ${data.value.matchDoneCount ?? 0}` },
  { key: 'communicationCount', label: '沟通消息', color: '#eb2f96', icon: MessageOutlined, tip: '站内沟通总数' },
  { key: 'labelCount', label: '标签数量', color: '#597ef7', icon: TagsOutlined, tip: `分类 ${data.value.classificationCount ?? 0} 个` },
  { key: 'loginCount', label: '登录记录', color: '#8c8c8c', icon: FileTextOutlined, tip: '累计登录次数' },
])

// 近 7 天趋势，柱状图最大值用于计算高度
const trend = computed(() => data.value.trend || [])
const trendMax = computed(() => {
  const values = trend.value.flatMap((d: any) => [Number(d.jd) || 0, Number(d.submit) || 0])
  return Math.max(1, ...values)
})
const barHeight = (v: any) => Math.round(((Number(v) || 0) / trendMax.value) * 100)
const trendJdTotal = computed(() => trend.value.reduce((s: number, d: any) => s + (Number(d.jd) || 0), 0))
const trendSubmitTotal = computed(() => trend.value.reduce((s: number, d: any) => s + (Number(d.submit) || 0), 0))

// 匹配等级分布
const matchDist = computed(() => [
  { name: '高匹配 ≥80%', value: data.value.matchHigh ?? 0, color: '#52c41a' },
  { name: '中匹配 60-79%', value: data.value.matchMid ?? 0, color: '#faad14' },
  { name: '低匹配 <60%', value: data.value.matchLow ?? 0, color: '#f5222d' },
])
const matchDistTotal = computed(() => matchDist.value.reduce((s, d) => s + d.value, 0))
const matchPercent = (v: number) => matchDistTotal.value ? Math.round(v / matchDistTotal.value * 100) : 0

// 岗位状态占比
const jdOnlinePercent = computed(() => {
  const total = (data.value.jdOnline ?? 0) + (data.value.jdOffline ?? 0)
  return total ? Math.round((data.value.jdOnline ?? 0) / total * 100) : 0
})

const recentColumns = [
  { title: '岗位', dataIndex: 'jdTitle', key: 'jdTitle' },
  { title: '求职者', dataIndex: 'resumeName', key: 'resumeName', width: 120 },
  { title: '匹配度', dataIndex: 'score', key: 'score', width: 110 },
  { title: '投递时间', dataIndex: 'createTime', key: 'createTime', width: 150 },
]

const scoreColor = (score: any) => {
  const s = Number(score)
  if (!s) return '#999'
  if (s >= 80) return '#52c41a'
  if (s >= 60) return '#faad14'
  return '#f5222d'
}

onMounted(async () => {
  loading.value = true
  try {
    const res = await dashboardCountApi({})
    data.value = res?.data || {}
  } catch (err: any) {
    message.warn(err?.msg || '统计信息加载失败')
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="dashboard">
    <div class="page-head">
      <h2>数据总览</h2>
      <span class="subtitle">平台运营核心指标一览</span>
    </div>

    <a-spin :spinning="loading">
      <!-- 核心指标卡 -->
      <a-row :gutter="[16, 16]">
        <a-col v-for="c in statCards" :key="c.key" :xs="24" :sm="12" :md="8" :lg="6">
          <a-card class="stat-card" :style="{ '--accent': c.color }">
            <div class="stat-icon"><component :is="c.icon" /></div>
            <div class="stat-body">
              <div class="card-label">{{ c.label }}</div>
              <div class="card-value" :style="{ color: c.color }">{{ data[c.key] ?? 0 }}</div>
              <div class="card-tip">{{ c.tip }}</div>
            </div>
          </a-card>
        </a-col>
      </a-row>

      <!-- 中间：趋势 + 匹配概览 + 岗位状态 -->
      <a-row :gutter="[16, 16]" class="section-row">
        <a-col :xs="24" :lg="14">
          <a-card title="近 7 日新增趋势" class="panel">
            <template #extra>
              <span class="legend"><i class="dot blue"></i>岗位 {{ trendJdTotal }}</span>
              <span class="legend"><i class="dot orange"></i>投递 {{ trendSubmitTotal }}</span>
            </template>
            <div class="trend-chart">
              <div v-for="d in trend" :key="d.date" class="trend-col">
                <div class="bars">
                  <div class="bar-wrap">
                    <div class="bar blue" :style="{ height: barHeight(d.jd) + '%' }" :title="`岗位 ${d.jd}`"></div>
                  </div>
                  <div class="bar-wrap">
                    <div class="bar orange" :style="{ height: barHeight(d.submit) + '%' }" :title="`投递 ${d.submit}`"></div>
                  </div>
                </div>
                <div class="trend-date">{{ d.date }}</div>
              </div>
            </div>
          </a-card>
        </a-col>

        <a-col :xs="24" :lg="10">
          <a-card title="人岗匹配概览" class="panel">
            <div class="match-panel">
              <div class="match-ring">
                <a-progress
                  type="circle"
                  :percent="Number(data.matchAvgScore || 0)"
                  :size="120"
                  :stroke-color="data.matchAvgScore >= 80 ? '#52c41a' : data.matchAvgScore >= 60 ? '#faad14' : '#f5222d'"
                >
                  <template #format="percent"><span class="ring-value">{{ percent }}<small>%</small></span></template>
                </a-progress>
                <div class="ring-label">平均匹配度</div>
              </div>
              <div class="match-levels">
                <div v-for="m in matchDist" :key="m.name" class="match-level">
                  <div class="ml-head">
                    <span>{{ m.name }}</span>
                    <span class="ml-value">{{ m.value }}</span>
                  </div>
                  <a-progress :percent="matchPercent(m.value)" :stroke-color="m.color" :show-info="false" size="small" />
                </div>
              </div>
            </div>
          </a-card>
        </a-col>
      </a-row>

      <!-- 岗位状态 + 招聘类型 + 最近投递 -->
      <a-row :gutter="[16, 16]" class="section-row">
        <a-col :xs="24" :md="8">
          <a-card title="岗位状态" class="panel">
            <div class="status-block">
              <div class="status-num">{{ data.jdOnline ?? 0 }}<span> / {{ data.jdCount ?? 0 }}</span></div>
              <div class="status-label">在招岗位占比</div>
              <a-progress :percent="jdOnlinePercent" stroke-color="#52c41a" />
            </div>
            <a-row class="mini-stat" :gutter="8">
              <a-col :span="12"><div class="mini-box"><RiseOutlined style="color:#52c41a" /> 上架 {{ data.jdOnline ?? 0 }}</div></a-col>
              <a-col :span="12"><div class="mini-box"><FallOutlined style="color:#f5222d" /> 下架 {{ data.jdOffline ?? 0 }}</div></a-col>
            </a-row>
          </a-card>
        </a-col>

        <a-col :xs="24" :md="8">
          <a-card title="招聘类型分布" class="panel">
            <div v-if="data.jdTypeDist && data.jdTypeDist.length" class="type-list">
              <div v-for="t in data.jdTypeDist" :key="t.name" class="type-item">
                <span class="type-name">{{ t.name }}</span>
                <a-progress :percent="data.jdCount ? Math.round(t.value / data.jdCount * 100) : 0" :show-info="false" size="small" stroke-color="#1772f6" />
                <span class="type-count">{{ t.value }}</span>
              </div>
            </div>
            <a-empty v-else description="暂无数据" />
          </a-card>
        </a-col>

        <a-col :xs="24" :md="8">
          <a-card title="求职者入职状态" class="panel">
            <div v-for="e in data.employmentDist || []" :key="e.name" class="type-item">
              <span class="type-name">{{ e.name }}</span>
              <a-progress
                :percent="data.resumeCount ? Math.round(e.value / data.resumeCount * 100) : 0"
                :show-info="false" size="small" :stroke-color="e.name === '已入职' ? '#52c41a' : e.name === '已离职' ? '#f5222d' : '#1772f6'"
              />
              <span class="type-count">{{ e.value }}</span>
            </div>
          </a-card>
        </a-col>
      </a-row>

      <!-- 最近投递 -->
      <a-row :gutter="[16, 16]" class="section-row">
        <a-col :span="24">
          <a-card title="最近投递动态" class="panel">
            <a-table :columns="recentColumns" :data-source="data.recentSubmits || []" row-key="id" size="small" :pagination="false">
              <template #bodyCell="{ column, record }">
                <template v-if="column.key === 'score'">
                  <span v-if="record.score" :style="{ color: scoreColor(record.score), fontWeight: 600 }">{{ record.score }}%</span>
                  <span v-else class="muted">待分析</span>
                </template>
              </template>
            </a-table>
          </a-card>
        </a-col>
      </a-row>
    </a-spin>
  </div>
</template>

<style scoped>
.page-head { display: flex; align-items: baseline; gap: 12px; margin-bottom: 16px; }
.page-head h2 { margin: 0; font-size: 20px; color: #152844; }
.subtitle { color: #8a94a6; font-size: 13px; }
.section-row { margin-top: 16px; }

.stat-card {
  border-radius: 10px;
  border-top: 3px solid var(--accent);
  transition: box-shadow 0.2s ease, transform 0.2s ease;
  :deep(.ant-card-body) { display: flex; align-items: center; gap: 14px; padding: 18px 20px; }
  &:hover { box-shadow: 0 6px 16px rgba(0,0,0,0.1); transform: translateY(-2px); }
}
.stat-icon {
  width: 48px; height: 48px; flex: 0 0 48px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 22px; color: var(--accent); background: #f5f7fa;
}
.stat-body { flex: 1; min-width: 0; }
.card-label { font-size: 13px; color: #6f6f6f; }
.card-value { margin-top: 4px; font-size: 26px; font-weight: 600; line-height: 1.2; }
.card-tip { margin-top: 4px; font-size: 12px; color: #9aa4b2; }

.panel { border-radius: 10px; }
.legend { margin-left: 14px; font-size: 12px; color: #6f6f6f; }
.dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 5px; }
.dot.blue { background: #1772f6; }
.dot.orange { background: #fa8c16; }

.trend-chart {
  display: flex; align-items: flex-end; gap: 8px; height: 200px; padding-top: 10px;
}
.trend-col { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; }
.bars { display: flex; align-items: flex-end; gap: 4px; flex: 1; width: 100%; justify-content: center; }
.bar-wrap { width: 16px; height: 100%; display: flex; align-items: flex-end; background: #f5f7fa; border-radius: 4px 4px 0 0; }
.bar { width: 100%; border-radius: 4px 4px 0 0; transition: height 0.4s ease; min-height: 2px; }
.bar.blue { background: linear-gradient(180deg, #69b1ff, #1772f6); }
.bar.orange { background: linear-gradient(180deg, #ffd591, #fa8c16); }
.trend-date { margin-top: 8px; font-size: 12px; color: #8a94a6; }

.match-panel { display: flex; align-items: center; gap: 24px; }
.match-ring { text-align: center; flex: 0 0 auto; }
.ring-value { font-size: 26px; font-weight: 600; color: #152844; }
.ring-value small { font-size: 14px; }
.ring-label { margin-top: 8px; font-size: 13px; color: #8a94a6; }
.match-levels { flex: 1; min-width: 0; }
.match-level { margin-bottom: 12px; &:last-child { margin-bottom: 0; } }
.ml-head { display: flex; justify-content: space-between; font-size: 13px; color: #4e5969; margin-bottom: 4px; }
.ml-value { font-weight: 600; color: #152844; }

.status-block { text-align: center; padding: 8px 0 12px; }
.status-num { font-size: 30px; font-weight: 600; color: #152844; }
.status-num span { font-size: 16px; color: #9aa4b2; font-weight: 400; }
.status-label { font-size: 13px; color: #8a94a6; margin: 4px 0 10px; }
.mini-stat { margin-top: 8px; }
.mini-box { background: #f7f9fc; border-radius: 6px; padding: 8px; text-align: center; font-size: 13px; color: #4e5969; }

.type-list, .panel > .type-item { padding-top: 4px; }
.type-item { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; &:last-child { margin-bottom: 0; } }
.type-name { width: 70px; flex: 0 0 70px; font-size: 13px; color: #4e5969; }
.type-count { width: 28px; text-align: right; font-size: 13px; font-weight: 600; color: #152844; }
.muted { color: #9aa4b2; }
</style>
