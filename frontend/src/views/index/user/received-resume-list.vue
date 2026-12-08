<template>
  <PageCard>
    <div class="received-content">
    <PageHeader :title="favoriteMode ? '收藏的简历' : '收到的简历'">
      <span v-if="searchForm.jdId" class="jd-filter-tag">
        {{ searchForm.jdId }} · {{ jdFilterTitle || '岗位' }}
        <a class="jd-filter-close" title="取消岗位筛选" @click="clearJdFilter">×</a>
      </span>
    </PageHeader>
    <div class="filter-bar" :class="{ 'batch-mode': selectedIds.length > 0 }">
      <a-checkbox
        :checked="allSelected"
        :indeterminate="someSelected"
        @change="(e) => toggleSelectAll(e.target.checked)"
      >全选</a-checkbox>
      <template v-if="!selectedIds.length">
        <a-input
          v-model:value="searchForm.title"
          placeholder="按岗位名称搜索"
          allow-clear
          class="filter-input"
          @pressEnter="handleSearch"
        />
        <a-input
          v-model:value="searchForm.resumeKeyword"
          placeholder="按简历字段搜索（姓名/学校/学历/手机等）"
          allow-clear
          class="filter-input wide"
          @pressEnter="handleSearch"
        />
        <a-select
          v-model:value="searchForm.resumeStatus"
          :options="statusOptions"
          allow-clear
          placeholder="处理状态：全部"
          class="filter-select"
          @change="handleSearch"
        />
        <a-select
          v-model:value="searchForm.matchLevel"
          :options="matchLevelOptions"
          allow-clear
          placeholder="AI匹配：全部"
          class="filter-select filter-select-sm"
          @change="handleSearch"
        />
        <a-button type="primary" @click="handleSearch">搜索</a-button>
        <a-button @click="handleReset">重置</a-button>
      </template>
      <template v-else>
        <span class="batch-count">已选择 {{ selectedIds.length }} 份</span>
        <a-select
          v-model:value="batchStatus"
          :options="statusOptions"
          allow-clear
          show-search
          option-filter-prop="label"
          placeholder="批量设置处理状态"
          class="batch-select"
        />
        <a-button type="primary" :loading="batchUpdating" @click="batchUpdateStatus">
          批量设置状态
        </a-button>
        <a-button @click="clearSelection">取消选择</a-button>
      </template>
    </div>

    <a-spin :spinning="loading" style="min-height: 200px;">
      <div class="list-content">
        <div class="submit-item" :class="{ 'is-selected': selectedIds.includes(item.id) }" v-for="item in submitData" :key="item.id">
          <div class="pi-head">
            <div class="pi-user">
              <a-checkbox
                class="item-checkbox"
                :checked="selectedIds.includes(item.id)"
                @change="(e) => toggleSelect(item.id, e.target.checked)"
              />
              <a-avatar :size="46" :src="avatarUrl(item.user_avatar)" class="pi-avatar">
                {{ nameText(item).charAt(0) }}
              </a-avatar>
              <div class="pi-user-info">
                <div class="pi-name-row">
                  <span class="pi-name">{{ nameText(item) }}</span>
                  <a-tooltip v-if="item.match_desc" overlay-class-name="match-tooltip" trigger="hover" placement="topLeft">
                    <template #title>
                      <div class="match-tip-content">
                        <div class="match-tip-title">
                          AI匹配：{{ matchLevelText(item.match_score) }}（{{ item.match_score }}分）
                        </div>
                        <div class="match-tip-body">
                          <div v-for="(line, li) in parseMatchDesc(item.match_desc)" :key="li" class="match-tip-line">
                            <strong v-if="line.label" class="match-tip-label">{{ line.label }}</strong>{{ line.text }}
                          </div>
                        </div>
                      </div>
                    </template>
                    <span class="pi-match" :class="matchClass(item.match_score)">AI匹配：{{ matchLevelText(item.match_score) }}</span>
                  </a-tooltip>
                </div>
                <div class="pi-sub">{{ subText(item) }}</div>
              </div>
            </div>
            <div class="pi-status">
              <span class="pi-label">简历处理状态</span>
              <a-select
                :value="item.resume_status || pendingStatusId"
                :options="statusOptions"
                allow-clear
                size="small"
                style="width: 132px"
                placeholder="待筛选"
                @change="(v) => handleStatusChange(item, v)"
              />
            </div>
          </div>

          <div class="pi-body">
            <div class="pi-field-row">
              <div class="pi-fields">
                <div class="pi-field">
                  <span class="pi-label">投递岗位</span>
                  <a
                    v-if="item.jd_id"
                    class="pi-value strong pi-jd-link"
                    :title="`查看岗位详情：${item.jd_title || ''}`"
                    @click="handleJdDetail(item)"
                  >{{ item.jd_title || '-' }}</a>
                  <span v-else class="pi-value strong">{{ item.jd_title || '-' }}</span>
                </div>
                <div class="pi-field">
                  <span class="pi-label">求职岗位</span>
                  <span class="pi-value">{{ item.resume_expect_jd || '-' }}</span>
                </div>
                <div class="pi-field">
                  <span class="pi-label">最近任职</span>
                  <span class="pi-value">{{ latestText(item) }}</span>
                </div>
              </div>
              <a-button type="link" class="pi-resume-btn" @click="handleResume(item)">查看简历</a-button>
            </div>
            <div class="pi-field-row">
              <div class="pi-fields">
                <div class="pi-field">
                  <span class="pi-label">投递时间</span>
                  <span class="pi-value">{{ item.create_time || '-' }}</span>
                </div>
              </div>
              <div class="pi-actions">
                <a-button size="small" class="pi-chat-btn" @click="openChat(item)">沟通</a-button>
                <a-tooltip v-if="hasActiveInterview(item)" title="当前面试未结束，完成或取消后才能安排下一轮">
                  <a-button size="small" type="primary" disabled>面试安排</a-button>
                </a-tooltip>
                <a-button v-else size="small" type="primary" @click="openInterviewModal(item)">面试安排</a-button>
                <a-button
                  type="link"
                  class="pi-favorite-btn"
                  :class="{ 'is-favorited': item.favorited }"
                  @click="toggleFavorite(item)"
                >{{ item.favorited ? '★ 已收藏' : '☆ 收藏' }}</a-button>
              </div>
            </div>
            <div v-if="item.interviewRounds && item.interviewRounds.length" class="pi-interviews">
              <span class="pi-label">面试安排</span>
              <div class="interview-round-row" v-for="r in item.interviewRounds" :key="r.id">
                <span class="round-no">第{{ r.round_no }}轮</span>
                <a-tag :color="roundStatusColor(r.status)">{{ roundStatusText(r.status) }}</a-tag>
                <span class="round-info">面试官：{{ r.interviewer_name || '-' }} · {{ r.scheduled_time || '待定' }}</span>
                <template v-if="!isRoundFinished(r)">
                  <a-button size="small" type="link" @click="openEditInterview(item, r)">修改</a-button>
                  <a-popconfirm title="确定取消该面试？" ok-text="是" cancel-text="否" @confirm="cancelInterview(r)">
                    <a-button size="small" type="link" danger>取消面试</a-button>
                  </a-popconfirm>
                </template>
              </div>
            </div>
          </div>

          <div class="pi-tags">
            <span class="pi-label">技能标签</span>
            <template v-if="item.resume_labels && item.resume_labels.length">
              <a-tag v-for="(t, i) in item.resume_labels" :key="i" color="blue">{{ t }}</a-tag>
            </template>
            <span v-else class="pi-muted">暂无技能标签</span>
          </div>
        </div>
        <a-empty v-if="!submitData || submitData.length <= 0" style="width: 100%;margin-top: 200px;"/>
      </div>
    </a-spin>

    <ResumeDetailView
      v-model:visible="resumeVisible"
      :resume="resumeData"
      :loading="resumeLoading"
      :avatar="currentItem && currentItem.user_avatar"
    >
      <template #headExtra>
        <a-tooltip v-if="currentItem && currentItem.match_desc" overlay-class-name="match-tooltip" trigger="hover" placement="topLeft">
          <template #title>
            <div class="match-tip-content">
              <div class="match-tip-title">
                AI匹配：{{ matchLevelText(currentItem.match_score) }}（{{ currentItem.match_score }}分）
              </div>
              <div class="match-tip-body">
                <div v-for="(line, li) in parseMatchDesc(currentItem.match_desc)" :key="li" class="match-tip-line">
                  <strong v-if="line.label" class="match-tip-label">{{ line.label }}</strong>{{ line.text }}
                </div>
              </div>
            </div>
          </template>
          <span class="pi-match" :class="matchClass(currentItem.match_score)">AI匹配：{{ matchLevelText(currentItem.match_score) }}</span>
        </a-tooltip>
      </template>
      <template #headActions>
        <div class="rd-status-select">
          <span class="rd-label">处理状态</span>
          <a-select
            :value="currentItem && (currentItem.resume_status || pendingStatusId)"
            :options="statusOptions"
            allow-clear
            size="small"
            style="width: 130px"
            placeholder="待筛选"
            @change="(v) => handleStatusChange(currentItem, v)"
          />
        </div>
        <a-button type="primary" size="small" @click="openChat(currentItem)">沟通</a-button>
      </template>
    </ResumeDetailView>

    <!-- 沟通弹窗（HR 视角，公共组件含话术模板） -->
    <ChatModal
      v-model:visible="chatVisible"
      :title="chatTitle"
      role="hr"
      sender-type="1"
      :user-id="chatCurrent && chatCurrent.user"
      :company-id="chatCurrent && chatCurrent.company"
      :jd-id="chatCurrent && chatCurrent.jd_id"
      my-label="我(HR)"
      other-label="求职者"
      input-placeholder="输入消息，回复求职者..."
      :show-invite="true"
      invite-label="已邀请发送简历"
    />

    <a-modal
      v-model:visible="interviewModalVisible"
      :title="interviewEditMode ? '修改面试安排' : '安排面试'"
      :confirm-loading="interviewSubmitting"
      :ok-text="interviewEditMode ? '保存修改' : '确认安排'"
      cancel-text="取消"
      @ok="submitInterview"
    >
      <a-form :label-col="{ span: 5 }" :wrapper-col="{ span: 18 }">
        <a-form-item label="候选人">
          <span>{{ interviewTarget?.resume_name || interviewTarget?.user_name || '求职者' }}</span>
        </a-form-item>
        <a-form-item label="面试官" required>
          <a-select
            v-model:value="interviewForm.interviewer_id"
            :options="interviewerOptions"
            placeholder="请选择面试官"
            show-search
            option-filter-prop="label"
          />
        </a-form-item>
        <a-form-item label="面试时间">
          <a-date-picker
            v-model:value="interviewForm.scheduled_time"
            show-time
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
            placeholder="选择面试时间"
          />
        </a-form-item>
        <a-form-item label="面试形式">
          <a-select v-model:value="interviewForm.interview_form" :options="[
            { label: '视频', value: 'video' }, { label: '现场', value: 'onsite' }, { label: '电话', value: 'phone' },
          ]" />
        </a-form-item>
        <a-form-item label="地点/链接">
          <a-input v-model:value="interviewForm.location" placeholder="现场地址或会议链接（选填）" />
        </a-form-item>
        <a-form-item v-if="!interviewEditMode" label="电话确认">
          <a-checkbox v-model:checked="interviewForm.confirmed">已与候选人电话确认沟通</a-checkbox>
        </a-form-item>
      </a-form>
    </a-modal>
    </div>
  </PageCard>
</template>

<script setup>
import {message} from "ant-design-vue";
import {ref, onMounted, computed, reactive, watch} from "vue";
import {useRoute, useRouter} from "vue-router";
import {batchUpdateStatusApi, listReceivedResumeApi, toggleFavoriteApi, updateStatusApi} from '/@/api/index/submit'
import {listUserJdApi} from '/@/api/index/jd'
import {listUserCompanyApi} from '/@/api/index/company'
import {detailApi} from '/@/api/index/resume'
import {listApi as listLabelList} from '/@/api/index/label'
import {createRoundApi, interviewerListApi, advanceApi, updateRoundApi, cancelRoundApi, listBySubmitApi} from '/@/api/index/interview'
import ChatModal from '/@/views/index/user/components/chat-modal.vue'
import ResumeDetailView from '/@/views/index/components/resume-detail-view.vue'
import {BASE_URL} from '/@/store/constants'
import {useUserStore} from "/@/store";
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'

const userStore = useUserStore();
const router = useRouter();
const route = useRoute();

const loading = ref(false)
const submitData = ref([])
const companyId = ref('')
const statusOptions = ref([])
const selectedIds = ref([])
const batchStatus = ref(undefined)
const batchUpdating = ref(false)
const allSelected = computed(() => submitData.value.length > 0 && selectedIds.value.length === submitData.value.length)
const someSelected = computed(() => selectedIds.value.length > 0 && !allSelected.value)

const searchForm = reactive({jdId: '', title: '', resumeKeyword: '', resumeStatus: undefined, matchLevel: undefined})
const favoriteMode = ref(false)
const jdFilterTitle = ref('')
const matchLevelOptions = [
  {label: '高', value: 'high'},
  {label: '中', value: 'mid'},
  {label: '低', value: 'low'},
]
// 分数 -> 等级文本
const matchLevelText = (score) => {
  const s = Number(score || 0)
  if (s >= 80) return '高'
  if (s >= 60) return '中'
  return '低'
}

const resumeVisible = ref(false)
const resumeLoading = ref(false)
const resumeData = ref(null)
const currentItem = ref(null)
const toArr = (x) => (Array.isArray(x) ? x : [])

// 面试安排弹窗
const interviewModalVisible = ref(false)
const interviewSubmitting = ref(false)
const interviewTarget = ref(null)
const interviewerOptions = ref([])
const interviewEditMode = ref(false)
const interviewRoundId = ref(null)
const interviewForm = reactive({
  interviewer_id: undefined,
  scheduled_time: undefined,
  interview_form: 'video',
  location: '',
  confirmed: false,
})

// 面试状态辅助
const TERMINAL = ['EVALUATED', 'PASSED', 'REJECTED', 'CANCELLED']
const isRoundFinished = (r) => TERMINAL.includes(r.status)
const hasActiveInterview = (item) => (item.interviewRounds || []).some(r => !isRoundFinished(r))
const roundStatusText = (s) => ({ INVITED: '已邀约', ACCEPTED: '已接受', INTERVIEWED: '已面试', EVALUATED: '已评价', PASSED: '已通过', REJECTED: '已淘汰', CANCELLED: '已取消' }[s] || s)
const roundStatusColor = (s) => ({ INVITED: 'blue', ACCEPTED: 'cyan', INTERVIEWED: 'processing', EVALUATED: 'gold', PASSED: 'green', REJECTED: 'red', CANCELLED: 'default' }[s] || 'default')

const loadInterviewerOptions = async () => {
  try {
    const res = await interviewerListApi({})
    interviewerOptions.value = (res?.data || []).map((u) => ({ label: u.name, value: u.id }))
  } catch (e) {
    interviewerOptions.value = []
  }
}

const openInterviewModal = async (item) => {
  interviewTarget.value = item
  interviewEditMode.value = false
  interviewRoundId.value = null
  interviewForm.interviewer_id = undefined
  interviewForm.scheduled_time = undefined
  interviewForm.interview_form = 'video'
  interviewForm.location = ''
  interviewForm.confirmed = false
  await loadInterviewerOptions()
  interviewModalVisible.value = true
}

const openEditInterview = async (item, round) => {
  interviewTarget.value = item
  interviewEditMode.value = true
  interviewRoundId.value = round.id
  interviewForm.interviewer_id = round.interviewer
  interviewForm.scheduled_time = round.scheduled_time || undefined
  interviewForm.interview_form = round.interview_form || 'video'
  interviewForm.location = round.location || ''
  interviewForm.confirmed = false
  await loadInterviewerOptions()
  interviewModalVisible.value = true
}

const cancelInterview = async (round) => {
  try {
    await cancelRoundApi({ round_id: round.id })
    message.success('面试已取消')
    await getList()
  } catch (err) {
    message.warn(err?.msg || '取消失败')
  }
}

const submitInterview = async () => {
  if (!interviewForm.interviewer_id) {
    message.warn('请选择面试官')
    return
  }
  interviewSubmitting.value = true
  try {
    if (interviewEditMode.value) {
      // 修改已有轮次
      await updateRoundApi({
        round_id: interviewRoundId.value,
        interviewer_id: interviewForm.interviewer_id,
        scheduled_time: interviewForm.scheduled_time || undefined,
        interview_form: interviewForm.interview_form,
        location: interviewForm.location,
      })
      message.success('面试安排已修改')
    } else {
      // 新增轮次
      const res = await createRoundApi({
        submit_id: interviewTarget.value.id,
        interviewer_id: interviewForm.interviewer_id,
        scheduled_time: interviewForm.scheduled_time || undefined,
        interview_form: interviewForm.interview_form,
        location: interviewForm.location,
      })
      // 勾选了电话确认则立即推进到 ACCEPTED（记录 confirm）
      if (interviewForm.confirmed && res?.data?.id) {
        await advanceApi({
          round_id: res.data.id,
          to_status: 'ACCEPTED',
          confirmed: true,
        })
      }
      message.success('面试安排成功')
    }
    interviewModalVisible.value = false
    await getList()
  } catch (err) {
    message.warn(err?.msg || (interviewEditMode.value ? '修改失败' : '面试安排失败'))
  } finally {
    interviewSubmitting.value = false
  }
}

// 沟通弹窗（HR 视角）
const chatVisible = ref(false)
const chatCurrent = ref(null)

const avatarUrl = (path) => {
  if (!path) return ''
  if (path.startsWith('http')) return path
  return BASE_URL + (path.startsWith('/') ? path : '/upload/' + path)
}

const nameText = (item) => {
  return item.resume_name || item.user_nickname || item.user_username || '未知求职者'
}

const subText = (item) => {
  const parts = []
  if (item.resume_education) parts.push(item.resume_education)
  if (item.resume_school) parts.push(item.resume_school)
  if (item.resume_intention_city) parts.push('期望城市：' + item.resume_intention_city)
  return parts.length ? parts.join(' · ') : '简历信息待完善'
}

const latestText = (item) => {
  const company = item.latest_company || ''
  const position = item.latest_position || ''
  if (company && position) return company + ' / ' + position
  return company || position || '-'
}

const matchClass = (score) => {
  const s = Number(score || 0)
  if (s >= 80) return 'high'
  if (s >= 60) return 'mid'
  return 'low'
}

// 分析文本按行拆分：把「综合：」「匹配度（n分）：」等标签与内容分开，便于标签加粗
const parseMatchDesc = (desc) => {
  if (!desc) return []
  return String(desc).split('\n').filter(line => line.trim()).map(line => {
    const idx = line.indexOf('：')
    if (idx > -1 && idx <= 12) {
      return { label: line.slice(0, idx + 1), text: line.slice(idx + 1) }
    }
    return { label: '', text: line }
  })
}

onMounted(() => {
  favoriteMode.value = String(route.query.favorite || '') === '1'
  searchForm.jdId = route.query.jdId ? String(route.query.jdId) : ''
  if (route.query.jdTitle) jdFilterTitle.value = String(route.query.jdTitle)
  loadJdFilterTitle()
  getList()
  getOptions()
})

watch(() => route.query.favorite, (value) => {
  const next = String(value || '') === '1'
  if (next !== favoriteMode.value) {
    favoriteMode.value = next
    getList()
  }
})

const getOptions = () => {
  listLabelList({type: 'status'}).then(res => {
    statusOptions.value = (res.data || []).map(t => ({label: t.title, value: t.id}))
  }).catch(() => {})
}

const loadJdFilterTitle = () => {
  if (!searchForm.jdId || jdFilterTitle.value) return
  listUserJdApi({userId: userStore.user_id}).then(res => {
    const hit = (res.data || []).find((item) => String(item.id) === searchForm.jdId)
    jdFilterTitle.value = hit ? hit.title : ''
  }).catch(() => {
    jdFilterTitle.value = ''
  })
}

const clearJdFilter = () => {
  searchForm.jdId = ''
  jdFilterTitle.value = ''
  selectedIds.value = []
  batchStatus.value = undefined
  const query = {...route.query}
  delete query.jdId
  delete query.jdTitle
  router.replace({name: route.name, query})
  getList()
}

// 「待筛选」为默认状态：记录未设置状态时，状态框也展示为已选中的「待筛选」
const pendingStatusId = computed(() => {
  const hit = statusOptions.value.find((t) => t.label === '待筛选')
  return hit ? hit.value : undefined
})

const getList = () => {
  loading.value = true
  let userId = userStore.user_id
  listUserCompanyApi({userId: userId}).then(res => {
    if (res.data && res.data.length > 0) {
      let company = res.data[0]
      companyId.value = company.id
      const params = {companyId: company.id}
      if (favoriteMode.value) params.favorite = 1
      if (searchForm.jdId) params.jd_id = searchForm.jdId
      if (searchForm.title.trim()) params.title = searchForm.title.trim()
      if (searchForm.resumeKeyword.trim()) params.resume_keyword = searchForm.resumeKeyword.trim()
      if (searchForm.resumeStatus) params.resume_status = searchForm.resumeStatus
      if (searchForm.matchLevel) params.match_level = searchForm.matchLevel
      listReceivedResumeApi(params).then(async res => {
        const list = res.data || []
        // 加载本公司全部面试轮次，按投递 id 分组，附到每条投递上
        try {
          const roundsRes = await listCompanyRoundsApi({})
          const bySubmit = {}
          for (const r of (roundsRes?.data || [])) {
            const sid = r.submit
            if (!bySubmit[sid]) bySubmit[sid] = []
            bySubmit[sid].push(r)
          }
          list.forEach(item => { item.interviewRounds = bySubmit[item.id] || [] })
        } catch (e) {
          list.forEach(item => { item.interviewRounds = [] })
        }
        submitData.value = list
        selectedIds.value = []
        batchStatus.value = undefined
        loading.value = false
      }).catch(err => {
        console.log(err)
        loading.value = false
      })
    } else {
      message.warn("请完善公司资料")
      loading.value = false
    }
  }).catch(err => {
    loading.value = false
  })
}

const handleSearch = () => {
  getList()
}

const handleReset = () => {
  searchForm.title = ''
  searchForm.resumeKeyword = ''
  searchForm.resumeStatus = undefined
  searchForm.matchLevel = undefined
  clearJdFilter()
}

const handleStatusChange = (item, value) => {
  updateStatusApi({id: item.id, resume_status: value || 0}).then(res => {
    if (res.code === 0) {
      item.resume_status = value || null
      message.success('处理状态已更新')
    } else {
      message.warn(res.msg || '更新失败')
    }
  }).catch(() => {
    message.warn('更新失败')
  })
}

const toggleFavorite = (item) => {
  toggleFavoriteApi({id: item.id}).then(res => {
    if (res.code === 0) {
      item.favorited = !!res.data.favorited
      message.success(res.msg || '操作成功')
      if (favoriteMode.value && !item.favorited) getList()
    } else {
      message.warn(res.msg || '操作失败')
    }
  }).catch(() => {
    message.warn('操作失败')
  })
}

const toggleSelect = (id, checked) => {
  if (checked) {
    if (!selectedIds.value.includes(id)) selectedIds.value.push(id)
  } else {
    selectedIds.value = selectedIds.value.filter((item) => item !== id)
  }
}

const toggleSelectAll = (checked) => {
  selectedIds.value = checked ? submitData.value.map((item) => item.id) : []
}

const clearSelection = () => {
  selectedIds.value = []
  batchStatus.value = undefined
}

const batchUpdateStatus = async () => {
  if (!selectedIds.value.length) {
    message.warn('请先选择简历')
    return
  }
  if (batchStatus.value === undefined || batchStatus.value === null || batchStatus.value === '') {
    message.warn('请选择处理状态')
    return
  }
  batchUpdating.value = true
  try {
    const res = await batchUpdateStatusApi({
      ids: selectedIds.value.join(','),
      resume_status: batchStatus.value || 0,
    })
    if (res.code === 0) {
      const statusId = batchStatus.value || 0
      const appliedStatus = statusId === 0 ? pendingStatusId.value : statusId
      submitData.value.forEach((item) => {
        if (selectedIds.value.includes(item.id)) item.resume_status = appliedStatus
      })
      message.success(res.msg || '批量更新成功')
      clearSelection()
    } else {
      message.warn(res.msg || '批量更新失败')
    }
  } catch (err) {
    message.warn('批量更新失败')
  } finally {
    batchUpdating.value = false
  }
}

// 跳转到岗位详情（新窗口打开，与前台其它列表一致）
const handleJdDetail = (item) => {
  if (!item.jd_id) {
    message.warn('该投递缺少岗位信息')
    return
  }
  const href = router.resolve({ name: 'jdDetail', query: { id: item.jd_id } }).href
  window.open(href, '_blank')
}

const handleResume = (item) => {
  if (!item.user) {
    message.warn('该投递缺少用户信息')
    return
  }
  currentItem.value = item
  resumeVisible.value = true
  resumeLoading.value = true
  detailApi({user: item.user})
    .then((res) => {
      if (res.code === 0 && res.data) {
        resumeData.value = res.data
      } else {
        resumeData.value = null
        message.warn(res.msg || '该用户暂无简历')
      }
    })
    .catch(() => {
      resumeData.value = null
      message.warn('简历获取失败')
    })
    .finally(() => {
      resumeLoading.value = false
    })
}

// ===== 沟通弹窗（HR 视角）=====
const chatTitle = computed(() => {
  if (!chatCurrent.value) return '沟通'
  return '沟通 - ' + nameText(chatCurrent.value) + ' - ' + (chatCurrent.value.jd_title || '岗位')
})

const openChat = (item) => {
  if (!item.user || !item.jd_id) {
    message.warn('该投递缺少求职者或岗位信息')
    return
  }
  chatCurrent.value = item
  chatVisible.value = true
}
</script>

<style scoped lang="less">
.received-content {
  flex: 1;

  .jd-filter-tag {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      margin-left: 12px;
      padding: 2px 8px;
      border-radius: 12px;
      background: #e8f3ff;
      color: #1772f6;
      font-size: 12px;
      font-weight: 400;
      vertical-align: middle;
    }

    .jd-filter-close {
      color: #1772f6;
      font-size: 16px;
      line-height: 14px;
      cursor: pointer;

      &:hover {
        color: #0f63e0;
      }
    }

  .filter-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    padding: 6px 8px;
    margin-bottom: 8px;
    border: 1px solid transparent;
    border-radius: 8px;

    .filter-input {
      width: 200px;

      &.wide {
        width: 300px;
      }
    }

    .filter-select {
      width: 160px;

      &.filter-select-sm {
        width: 110px;
      }
    }

    .batch-count {
      color: #4e5969;
      font-size: 13px;
    }

    .batch-select {
      width: 180px;
    }

    &.batch-mode {
      background: #f7faff;
      border: 1px solid #e6eefb;
    }
  }
}

.submit-item {
  background: #fff;
  border: 1px solid #eef1f6;
  border-radius: 8px;
  padding: 16px 18px;
  margin-top: 12px;
  transition: all 0.2s;

  &:hover {
    border-color: #cfe0f8;
    box-shadow: 0 4px 14px rgba(70, 132, 226, 0.1);
  }

  &.is-selected {
    background: #f8fbff;
    border-color: #91bdff;
  }

  .item-checkbox {
    flex: none;
  }

  .pi-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
  }

  .pi-user {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .pi-avatar {
    flex: none;
    background: #4684e2;
    color: #fff;
    font-weight: 600;
  }

  .pi-user-info {
    min-width: 0;
  }

  .pi-name-row {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }

  .pi-name {
    font-size: 16px;
    font-weight: 700;
    color: #152844;
    line-height: 22px;
  }

  .pi-match {
    font-size: 12px;
    font-weight: 600;
    line-height: 18px;
    padding: 0 8px;
    border-radius: 9px;
    border: 1px solid transparent;

    &.high {
      color: #0a7d3f;
      background: #eaf8f0;
      border-color: #b9e6cd;
    }

    &.mid {
      color: #1a5fb4;
      background: #eef4fd;
      border-color: #c6dbf7;
    }

    &.low {
      color: #b35b00;
      background: #fff5e6;
      border-color: #ffd8a8;
    }
  }

  .pi-sub {
    margin-top: 4px;
    font-size: 13px;
    color: #8a97a5;
  }

  .pi-status {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: none;
  }

  .pi-label {
    color: #9aa7b3;
    font-size: 13px;
    flex: none;
  }

  .pi-tags {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px dashed #eef1f6;
  }

  .pi-muted {
    color: #b3bcc6;
    font-size: 13px;
  }

  .pi-link {
    color: #4684e2;
    cursor: pointer;
    font-size: 13px;

    &:hover {
      text-decoration: underline;
    }
  }

  .pi-body {
    margin-top: 12px;
  }

  .pi-field-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    min-width: 0;

    & + .pi-field-row {
      margin-top: 10px;
    }
  }

  .pi-resume-btn {
    padding: 0;
    height: auto;
    flex: none;
  }

  .pi-fields {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 28px;
    min-width: 0;
  }

  .pi-field {
    display: flex;
    align-items: baseline;
    gap: 8px;
    font-size: 14px;
    min-width: 0;
  }

  .pi-value {
    color: #4d4d4d;
    word-break: break-all;

    &.strong {
      color: #152844;
      font-weight: 600;
    }
  }

  // 投递岗位：可点击跳转岗位详情
  .pi-jd-link {
    color: #4684e2;
    cursor: pointer;
    display: inline-block;

    &:hover {
      text-decoration: underline;
    }
  }

}


.pi-interviews {
  margin: 8px 0;
  padding: 8px 10px;
  background: #f7f9fc;
  border-radius: 4px;
  font-size: 12px;
}
.interview-round-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 0;
  flex-wrap: wrap;
}
.round-no { font-weight: 600; color: #152844; }
.round-info { color: #666; flex: 1; min-width: 160px; }

.pi-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: none;
  .pi-chat-btn {
    border-radius: 4px;
  }
  .pi-favorite-btn {
    padding: 0;
    height: auto;
    color: #8a97a5;
    &.is-favorited {
      color: #faad14;
    }
    &:hover {
      color: #faad14;
    }
  }
}
</style>
