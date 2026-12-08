<template>
  <PageCard>
    <PageHeader title="AI求职" subtitle="根据简历与求职意向智能推荐合适岗位" />
    <div class="list-content">
      <a-spin :spinning="initialLoading" style="min-height: 200px;">
        <!-- 简历不完整提示 -->
        <div v-if="!eligible" class="notice-card">
          <a-empty description="请完善简历和求职意向" />
          <p class="notice-tip">AI求职需要你的简历与求职意向（期望岗位、意向城市、期望薪资）才能为你智能匹配岗位。</p>
          <a-button type="primary" @click="goResume">去完善简历</a-button>
        </div>

        <div v-else>
          <!-- 操作区 -->
          <div class="action-bar">
            <div class="action-hint">根据你的简历与求职意向，智能筛选并推荐适合你的岗位</div>
            <a-button type="primary" :loading="running" @click="startSearch">
              {{ currentTask && currentTask.status === 'done' ? '重新触发 AI 求职' : '开始 AI 求职' }}
            </a-button>
          </div>

          <!-- 进度区 -->
          <div v-if="running || (currentTask && currentTask.status === 'running')" class="progress-card">
            <div class="progress-label">{{ currentTask?.stage_tip || '正在为你分析岗位…' }}</div>
            <a-progress :percent="currentTask?.progress || 0" :status="currentTask?.status === 'failed' ? 'exception' : 'active'" />
            <div class="quality-tips">
              <p>提升求职质量的小建议：</p>
              <ul>
                <li>简历中补充技能标签与项目经历，可显著提升匹配准确度</li>
                <li>填写明确的期望岗位与意向城市，让推荐更聚焦</li>
                <li>定期更新简历，跟上你的最新经历</li>
              </ul>
            </div>
          </div>

          <!-- 失败提示 -->
          <div v-if="currentTask && currentTask.status === 'failed'" class="fail-card">
            <a-alert type="error" show-icon :message="currentTask.error_msg || '生成失败，请重试'" />
          </div>

          <!-- 降级提示 -->
          <div v-if="currentTask?.degrade_reason" class="degrade-card">
            <a-alert type="warning" show-icon :message="currentTask.degrade_reason" />
          </div>

          <!-- 结果列表 -->
          <div v-if="currentTask && currentTask.status === 'done'" class="result-area">
            <div v-if="results.length === 0" class="empty-result">
              <a-empty description="暂未找到匹配的岗位" />
              <p>建议完善简历中的期望岗位、技能标签后再试。</p>
            </div>
            <div v-else class="jd-list">
              <div class="jd-card" v-for="item in results" :key="item.id" @click="goDetail(item)">
                <div class="jd-main">
                  <div class="jd-title-row">
                    <span class="jd-name">{{ item.jd_title || item.job_title || '未知岗位' }}</span>
                    <span class="salary">{{ item.jd_salary || item.job_salary || '面议' }}</span>
                  </div>
                  <div class="jd-meta">
                    <span v-if="item.jd_location || item.job_location">{{ item.jd_location || item.job_location }}</span>
                    <span class="match-reason">{{ item.match_reason }}</span>
                  </div>
                </div>
                <a-button type="primary" size="small" class="jd-apply-btn" @click.stop="applyJd(item)">投递简历</a-button>
              </div>
            </div>
          </div>
        </div>
      </a-spin>
    </div>
  </PageCard>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { eligibilityAiSearchJdApi, detailAiSearchJdApi, triggerAiSearchJdApi } from '/@/api/index/aiSearchJd'
import { applyJd } from '/@/utils/apply-jd'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'

const router = useRouter()
const initialLoading = ref(true)
const eligible = ref(true)
const currentTask = ref<any>(null)
const pollTimer = ref<any>(null)
const starting = ref(false)

const running = computed(() =>
  !!currentTask.value && ['queued', 'running'].includes(currentTask.value.status)
)
const results = computed(() => currentTask.value?.results || [])

onMounted(async () => {
  await loadEligibility()
  if (eligible.value) {
    await loadTaskDetail()
  }
  initialLoading.value = false
})

onUnmounted(() => stopPolling())

async function loadEligibility() {
  try {
    const res = await eligibilityAiSearchJdApi()
    eligible.value = res.code === 0 && res.data?.eligible
  } catch (e) {
    eligible.value = false
  }
}

async function loadTaskDetail() {
  try {
    const res = await detailAiSearchJdApi()
    if (res.code === 0) {
      currentTask.value = res.data || null
      if (currentTask.value && ['queued', 'running'].includes(currentTask.value.status)) {
        startPolling()
      } else {
        stopPolling()
      }
    }
  } catch (e) {
    console.error(e)
  }
}

async function startSearch() {
  if (starting.value) return
  starting.value = true
  stopPolling()
  currentTask.value = null
  try {
    const res = await triggerAiSearchJdApi()
    if (res.code === 0) {
      message.success('已开始 AI 求职')
      currentTask.value = { status: 'queued', progress: 0, stage_tip: '任务已排队，即将开始…', results: [] }
      await loadTaskDetail()
      startPolling()
    } else {
      message.error(res.msg || '触发失败')
    }
  } catch (e) {
    message.error('触发失败，请稍后重试')
  } finally {
    starting.value = false
  }
}

function startPolling() {
  if (pollTimer.value) return
  pollTimer.value = setInterval(async () => {
    await loadTaskDetail()
  }, 1500)
}

function stopPolling() {
  if (pollTimer.value) {
    clearInterval(pollTimer.value)
    pollTimer.value = null
  }
}

function goResume() {
  router.push({ name: 'resumeEditView' })
}

function goDetail(item: any) {
  const jdId = item.jd || item.job
  if (!jdId) return
  const href = router.resolve({ name: 'jdDetail', query: { id: jdId } }).href
  window.open(href, '_blank')
}
</script>

<style scoped lang="less">
.list-content { min-height: 200px; }

.notice-card { text-align: center; padding: 40px 0; .notice-tip { color: #666; margin: 16px 0; } }
.action-bar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; gap: 16px; .action-hint { color: #666; font-size: 14px; } }
.progress-card { background: #fff; border-radius: 8px; padding: 20px; margin-bottom: 20px; .progress-label { color: #152844; margin-bottom: 12px; font-weight: 500; } }
.quality-tips { margin-top: 16px; padding: 12px 16px; background: #f0f7ff; border-radius: 6px; color: #555; font-size: 13px; p { margin: 0 0 6px; font-weight: 600; } ul { margin: 0; padding-left: 20px; } li { margin: 4px 0; } }
.fail-card, .degrade-card { margin-bottom: 20px; }
.result-area { .empty-result { text-align: center; padding: 40px 0; color: #999; } }
.jd-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.jd-card { display: flex; align-items: center; gap: 12px; padding: 18px 16px; background: #fff; border-radius: 8px; cursor: pointer; transition: box-shadow 0.2s; &:hover { box-shadow: 0 4px 16px rgba(31,56,88,0.1); } .jd-main { flex: 1; min-width: 0; } .jd-title-row { display: flex; align-items: baseline; gap: 12px; margin-bottom: 8px; .jd-name { font-size: 17px; font-weight: 600; color: #152844; } .salary { font-size: 16px; font-weight: 600; color: #fe574a; } } .jd-meta { display: flex; flex-wrap: wrap; gap: 8px 16px; font-size: 13px; color: #666; .match-reason { color: #4684e2; } } .jd-apply-btn { flex: none; } }
@media (max-width: 900px) { .jd-list { grid-template-columns: 1fr; } }
</style>
