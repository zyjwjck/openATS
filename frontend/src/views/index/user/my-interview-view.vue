<template>
  <PageCard>
    <PageHeader title="我的面试" subtitle="查看面试邀约、状态与逐轮结果" />
    <a-spin :spinning="loading">
      <a-empty v-if="!rounds.length" description="暂无面试安排" style="margin-top: 200px" />
      <div v-else class="round-list">
        <div class="round-card" v-for="item in rounds" :key="item.id">
          <div class="round-head">
            <span class="round-title">{{ item.jd_title || '岗位' }} · 第 {{ item.round_no }} 轮面试</span>
            <a-tag :color="statusColor(item.status)">{{ statusText(item.status) }}</a-tag>
          </div>
          <div class="round-meta">
            <span>预计时间：{{ item.scheduled_time || '待定' }}</span>
            <span>形式：{{ formText(item.interview_form) }}</span>
            <span v-if="item.passed !== null && item.passed !== undefined" :class="['round-pass', item.passed ? 'pass' : 'fail']">
              {{ item.passed ? '本轮通过' : '本轮未通过' }}
            </span>
          </div>
          <div class="round-actions" v-if="item.status === 'INVITED'">
            <a-button type="primary" size="small" :loading="respondingId === item.id" @click="respond(item)">
              接受邀约
            </a-button>
          </div>
        </div>
      </div>
    </a-spin>
  </PageCard>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import PageCard from '/@/views/index/components/page-card.vue'
import PageHeader from '/@/views/index/components/page-header.vue'
import { myStatusApi, respondApi } from '/@/api/index/interview'

const loading = ref(false)
const rounds = ref([])
const respondingId = ref(null)
const STATUS_MAP = { INVITED: '待确认', ACCEPTED: '已确认', INTERVIEWED: '面试中', EVALUATED: '已结束', PASSED: '已通过', REJECTED: '已淘汰' }
const statusText = (s) => STATUS_MAP[s] || s || '-'
const statusColor = (s) => ({ INVITED: 'blue', ACCEPTED: 'cyan', INTERVIEWED: 'processing', EVALUATED: 'gold', PASSED: 'green', REJECTED: 'red' }[s] || 'default')
const formText = (f) => ({ onsite: '现场', video: '视频', phone: '电话' }[f] || f || '-')

const load = async () => {
  loading.value = true
  try {
    const res = await myStatusApi({})
    rounds.value = res?.data || []
  } catch (e) {
    message.warn('加载面试状态失败')
  } finally {
    loading.value = false
  }
}

const respond = async (item) => {
  respondingId.value = item.id
  try {
    await respondApi({ round_id: item.id })
    message.success('已接受邀约')
    await load()
  } catch (err) {
    message.warn(err?.msg || '操作失败')
  } finally {
    respondingId.value = null
  }
}

onMounted(load)
</script>

<style scoped lang="less">
.round-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.round-card {
  background: #fff;
  border: 1px solid #eef1f6;
  border-radius: 8px;
  padding: 16px 18px;
  transition: all 0.2s;

  &:hover {
    border-color: #cfe0f8;
    box-shadow: 0 4px 14px rgba(70, 132, 226, 0.1);
  }
}

.round-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}

.round-title {
  color: #152844;
  font-weight: 600;
  font-size: 15px;
}

.round-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
  font-size: 13px;
  color: #666;
}

.round-pass {
  &.pass { color: #52c41a; font-weight: 500; }
  &.fail { color: #ff4d4f; font-weight: 500; }
}

.round-actions {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #eef1f6;
}
</style>