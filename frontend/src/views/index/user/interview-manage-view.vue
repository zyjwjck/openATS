<template>
  <PageCard>
    <PageHeader title="面试管理" :subtitle="`共 ${rounds.length} 场面试`">
      <a-button @click="load">刷新</a-button>
    </PageHeader>
    <a-spin :spinning="loading">
      <a-empty v-if="!rounds.length" description="暂无面试安排" style="margin-top: 200px" />
      <a-row :gutter="[16, 16]">
        <a-col v-for="r in rounds" :key="r.id" :xs="24" :md="12" :lg="8">
          <a-card size="small" class="interview-card">
            <template #title>
              <div class="card-title">
                <span class="round-badge">第 {{ r.round_no }} 轮</span>
                <span class="card-title-text">{{ r.jd_title || '岗位' }}</span>
              </div>
            </template>
            <template #extra>
              <a-tag :color="statusColor(r.status)">{{ statusText(r.status) }}</a-tag>
            </template>

            <div class="candidate-row">
              <span class="candidate-avatar">{{ (r.candidate_name || r.candidate_username || '?').charAt(0) }}</span>
              <div class="candidate-info">
                <div class="candidate-name">{{ r.candidate_name || r.candidate_username || '未知候选人' }}</div>
                <div class="candidate-sub">账号：{{ r.candidate_username || '-' }}</div>
              </div>
            </div>

            <div class="meta-row"><span class="meta-label">面试官</span><span>{{ r.interviewer_name || '-' }}</span></div>
            <div class="meta-row"><span class="meta-label">面试时间</span><span>{{ r.scheduled_time || '待定' }}</span></div>
            <div class="meta-row"><span class="meta-label">形式</span><span>{{ formText(r.interview_form) }}</span></div>
            <div class="meta-row"><span class="meta-label">是否通过</span><span>{{ r.passed === null || r.passed === undefined ? '-' : (r.passed ? '通过' : '未通过') }}</span></div>
            <div class="meta-row"><span class="meta-label">评级</span><span>{{ ratingText(r.rating) }}</span></div>
            <div v-if="r.comment" class="comment-box"><b>面试意见：</b>{{ r.comment }}</div>

            <div class="round-actions">
              <a-button v-if="r.status === 'INVITED'" size="small" @click="advanceRound(r, 'ACCEPTED', true)">电话确认接受</a-button>
              <a-button v-if="r.status === 'ACCEPTED'" size="small" type="primary" @click="advanceRound(r, 'INTERVIEWED')">标记已面试</a-button>
              <a-button v-if="r.status === 'INTERVIEWED'" size="small" @click="openResultModal(r)">录入结果</a-button>
              <a-button size="small" @click="openTimeline(r)">流转记录</a-button>
            </div>
          </a-card>
        </a-col>
      </a-row>
    </a-spin>

    <a-modal v-model:visible="timelineVisible" :title="timelineTitle" :footer="null" width="560px">
      <a-spin :spinning="timelineLoading">
        <a-timeline v-if="events.length">
          <a-timeline-item v-for="e in events" :key="e.id">
            <div>{{ e.from_status ? statusText(e.from_status) : '开始' }} → <b>{{ statusText(e.to_status) }}</b></div>
            <div class="tl-meta">{{ actorText(e.actor_type) }} · {{ e.create_time }}</div>
            <div v-if="e.note" class="tl-note" :class="{ 'over-rule': e.note.includes('越规则') || e.note.includes('软约束') }">{{ e.note }}</div>
          </a-timeline-item>
        </a-timeline>
        <a-empty v-else description="暂无流转记录" />
      </a-spin>
    </a-modal>

    <a-modal
      v-model:visible="resultModalVisible"
      title="录入面试结果"
      :confirm-loading="resultSubmitting"
      ok-text="提交"
      cancel-text="取消"
      @ok="submitResult"
    >
      <a-form :label-col="{ span: 5 }" :wrapper-col="{ span: 18 }">
        <a-form-item label="是否通过">
          <a-radio-group v-model:value="resultForm.passed">
            <a-radio :value="true">通过</a-radio>
            <a-radio :value="false">未通过</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item label="评级">
          <a-select v-model:value="resultForm.rating" :options="[
            { label: '高', value: 'high' }, { label: '中', value: 'mid' }, { label: '低', value: 'low' },
          ]" />
        </a-form-item>
        <a-form-item label="面试意见">
          <a-textarea v-model:value="resultForm.comment" :rows="4" placeholder="请输入面试意见（仅内部可见）" />
        </a-form-item>
      </a-form>
      <p class="result-tip">提示：按设计，面试意见应由本轮面试官录入；HR 代录时请确认信息来源。</p>
    </a-modal>
  </PageCard>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import PageCard from '/@/views/index/components/page-card.vue'
import PageHeader from '/@/views/index/components/page-header.vue'
import {
  listCompanyRoundsApi, advanceApi, submitResultApi, timelineApi,
} from '/@/api/index/interview'

const loading = ref(false)
const rounds = ref([])
const STATUS_MAP = {
  INVITED: '已邀约', ACCEPTED: '已接受', INTERVIEWED: '已面试',
  EVALUATED: '已评价', PASSED: '已通过', REJECTED: '已淘汰',
}
const statusText = (s) => STATUS_MAP[s] || s || '-'
const statusColor = (s) => ({ INVITED: 'blue', ACCEPTED: 'cyan', INTERVIEWED: 'processing', EVALUATED: 'gold', PASSED: 'green', REJECTED: 'red' }[s] || 'default')
const formText = (f) => ({ onsite: '现场', video: '视频', phone: '电话' }[f] || f || '-')
const ratingText = (r) => ({ high: '高', mid: '中', low: '低' }[r] || '-')
const actorText = (a) => ({ hr: 'HR', interviewer: '面试官', candidate: '候选人' }[a] || a || '系统')

const load = async () => {
  loading.value = true
  try {
    const res = await listCompanyRoundsApi({})
    rounds.value = res?.data || []
  } catch (e) {
    message.warn('加载面试列表失败')
  } finally {
    loading.value = false
  }
}

const advanceRound = async (r, toStatus, confirmed = false) => {
  try {
    await advanceApi({ round_id: r.id, to_status: toStatus, confirmed })
    message.success('状态已更新')
    await load()
  } catch (err) {
    message.warn(err?.msg || '更新失败')
  }
}

// 流转时间线弹窗
const timelineVisible = ref(false)
const timelineLoading = ref(false)
const timelineTitle = ref('流转记录')
const events = ref([])

const openTimeline = async (r) => {
  timelineTitle.value = `第 ${r.round_no} 轮 · ${r.jd_title || '面试'} · 流转记录`
  timelineVisible.value = true
  timelineLoading.value = true
  events.value = []
  try {
    const res = await timelineApi({ round_id: r.id })
    events.value = res?.data || []
  } catch (e) {
    message.warn('加载流转记录失败')
  } finally {
    timelineLoading.value = false
  }
}

// 录入结果弹窗
const resultModalVisible = ref(false)
const resultSubmitting = ref(false)
const resultTarget = ref(null)
const resultForm = reactive({ passed: true, rating: 'mid', comment: '' })

const openResultModal = (r) => {
  resultTarget.value = r
  resultForm.passed = true
  resultForm.rating = 'mid'
  resultForm.comment = ''
  resultModalVisible.value = true
}

const submitResult = async () => {
  resultSubmitting.value = true
  try {
    await submitResultApi({
      round_id: resultTarget.value.id,
      passed: resultForm.passed,
      rating: resultForm.rating,
      comment: resultForm.comment,
    })
    message.success('面试结果已提交')
    resultModalVisible.value = false
    await load()
  } catch (err) {
    message.warn(err?.msg || '提交失败')
  } finally {
    resultSubmitting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.interview-card { margin-bottom: 4px; }
.card-title { display: flex; align-items: center; gap: 8px; }
.round-badge {
  display: inline-block; padding: 1px 8px; border-radius: 10px;
  background: #e6f4ff; color: #1677ff; font-size: 12px; font-weight: 600;
}
.card-title-text { font-weight: 600; color: #152844; max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.candidate-row { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid #f0f0f0; margin-bottom: 8px; }
.candidate-avatar {
  width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
  background: #1677ff; color: #fff; display: flex; align-items: center; justify-content: center; font-weight: 600;
}
.candidate-info { min-width: 0; }
.candidate-name { font-weight: 600; font-size: 14px; color: #152844; }
.candidate-sub { font-size: 12px; color: #999; }
.meta-row { display: flex; justify-content: space-between; font-size: 13px; color: #444; margin: 4px 0; }
.meta-label { color: #999; }
.comment-box { font-size: 12px; color: #666; background: #fafafa; padding: 6px 8px; border-radius: 4px; margin-top: 6px; }
.round-actions { margin-top: 12px; display: flex; gap: 8px; flex-wrap: wrap; }
.tl-meta { font-size: 12px; color: #999; margin-top: 2px; }
.tl-note { font-size: 12px; color: #666; margin-top: 2px; }
.tl-note.over-rule { color: #f5222d; font-weight: 600; }
.result-tip { font-size: 12px; color: #999; margin: 8px 0 0; }
</style>