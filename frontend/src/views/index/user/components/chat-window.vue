<template>
  <div class="chat-window">
    <!-- 岗位预览条 -->
    <div v-if="jdInfo" class="chat-jd-preview" @click="openJdDetail">
      <div class="cj-icon">岗</div>
      <div class="cj-main">
        <div class="cj-title">{{ jdInfo.title || '岗位详情' }}</div>
        <div class="cj-meta">
          <span v-if="jdInfo.company_title">{{ jdInfo.company_title }}</span>
          <span v-if="jdInfo.salary">{{ jdInfo.salary }}</span>
          <span v-if="jdInfo.location">{{ jdInfo.location }}</span>
          <span v-if="jdInfo.jd_type">{{ jdInfo.jd_type }}</span>
        </div>
      </div>
      <span class="cj-link">查看岗位 →</span>
    </div>

    <!-- 消息历史 -->
    <div class="chat-history" ref="historyRef">
      <div
        v-for="(m, i) in chatData"
        :key="i"
        class="chat-row"
        :class="String(m.sender_type) === String(senderType) ? 'mine' : 'other'"
      >
        <div class="chat-meta">
          {{ String(m.sender_type) === String(senderType) ? myLabel : otherLabel }} · {{ formatTime(m.create_time) }}
        </div>
        <div v-if="m.is_resume && String(m.sender_type) === senderType" class="chat-resume-card" @click="openResumeDetail">
          <div class="cr-icon">简</div>
          <div class="cr-main">
            <div class="cr-title">{{ resumePreviewName }}</div>
            <div class="cr-meta">
              <span v-if="resumeData && resumeData.education">{{ resumeData.education }}</span>
              <span v-if="resumeData && resumeData.school">{{ resumeData.school }}</span>
              <span v-if="resumeData && resumeData.expect_jd">{{ resumeData.expect_jd }}</span>
              <span v-if="resumeData && resumeData.intention_city">{{ resumeData.intention_city }}</span>
            </div>
          </div>
          <span class="cr-link">预览 →</span>
        </div>
        <div v-else-if="m.is_resume" class="chat-resume">📎 {{ inviteLabel }}</div>
        <div class="chat-bubble">{{ m.content }}</div>
      </div>
      <div v-if="!chatData.length" class="chat-empty">
        {{ conversationReady ? '暂无沟通记录，发送消息开始对话' : emptyText }}
      </div>
    </div>

    <!-- 输入区 -->
    <div class="chat-input-box">
      <a-textarea
        v-model:value="chatText"
        :placeholder="conversationReady ? inputPlaceholder : emptyText"
        :rows="3"
        :disabled="!conversationReady"
        class="chat-textarea"
      />
      <div class="chat-toolbar">
        <div class="template-area" @click.stop>
          <a-button size="small" type="text" class="template-trigger" @click="toggleTemplates">
            话术模板 {{ templateOpen ? '▴' : '▾' }}
          </a-button>
          <div v-if="templateOpen" class="tpl-popover">
            <div class="tpl-popover-head">
              <span class="tpl-title">话术模板</span>
              <a-button type="link" size="small" @click="openManage">管理</a-button>
            </div>
            <div class="tpl-tip">点击模板即可带入输入框</div>
            <div class="tpl-list">
              <div v-for="t in templates" :key="t.id" class="tpl-item" @click="applyTemplate(t)">
                <div class="tpl-item-title">{{ t.title || '未命名话术' }}</div>
                <div class="tpl-item-content">{{ t.content }}</div>
              </div>
              <div v-if="!templates.length" class="tpl-empty">暂无话术模板，点「管理」新增</div>
            </div>
          </div>
        </div>
        <div class="chat-btns">
          <a-popconfirm
            v-if="showInvite"
            title="确定邀请求职者发送简历?"
            ok-text="是"
            cancel-text="否"
            @confirm="inviteResume"
          >
            <a-button :disabled="!conversationReady">邀请发送简历</a-button>
          </a-popconfirm>
          <a-popconfirm
            v-if="showSendResume"
            :title="sendResumeConfirm"
            ok-text="是"
            cancel-text="否"
            @confirm="sendResume"
          >
            <a-button :disabled="!conversationReady">发送简历</a-button>
          </a-popconfirm>
          <a-button type="primary" :disabled="!conversationReady" @click="sendChat">发送</a-button>
        </div>
      </div>
    </div>

    <!-- 话术模板管理弹窗 -->
    <a-modal
      v-model:visible="manageVisible"
      title="话术模板管理"
      :footer="null"
      :width="560"
      :body-style="{ padding: '16px 20px 20px' }"
    >
      <a-form layout="vertical" class="tpl-form">
        <a-form-item label="模板名称">
          <a-input v-model:value="tplForm.title" placeholder="如：邀约面试" maxlength="40" />
        </a-form-item>
        <a-form-item label="话术内容">
          <a-textarea v-model:value="tplForm.content" placeholder="请输入话术内容" :rows="3" maxlength="1000" />
        </a-form-item>
        <div class="tpl-form-btns">
          <a-button @click="resetTplForm">清空</a-button>
          <a-button type="primary" @click="saveTemplate">{{ editingId ? '保存修改' : '新增模板' }}</a-button>
        </div>
      </a-form>
      <a-divider style="margin: 16px 0" />
      <div class="tpl-manage-list">
        <div v-for="t in templates" :key="t.id" class="tpl-manage-item">
          <div class="tpl-manage-info">
            <div class="tpl-manage-name">{{ t.title || '未命名话术' }}</div>
            <div class="tpl-manage-content">{{ t.content }}</div>
          </div>
          <div class="tpl-manage-ops">
            <a @click="editTemplate(t)">编辑</a>
            <a-popconfirm title="确定删除该话术模板?" ok-text="是" cancel-text="否" @confirm="removeTemplate(t)">
              <a class="danger-link">删除</a>
            </a-popconfirm>
          </div>
        </div>
        <div v-if="!templates.length" class="tpl-empty">暂无话术模板</div>
      </div>
    </a-modal>

    <!-- 简历详情弹窗 -->
    <a-modal
      v-model:visible="resumeVisible"
      title="简历详情"
      :footer="null"
      :width="720"
      :body-style="{ maxHeight: '72vh', overflowY: 'auto' }"
    >
      <a-spin :spinning="resumeLoading">
        <div v-if="resumeData" class="resume-detail">
          <div class="rd-head">
            <a-avatar :size="64" class="rd-avatar">{{ (resumeData.name || '?').charAt(0) }}</a-avatar>
            <div class="rd-info">
              <div class="rd-name">{{ resumeData.name || '未填写姓名' }}</div>
              <div class="rd-line">
                <span>{{ resumeData.sex || '未知' }}</span>
                <span>{{ resumeData.education || '学历未知' }}</span>
                <span>{{ resumeData.school || '学校未知' }}</span>
                <span v-for="(t, i) in labelTitles" :key="'label' + i">{{ t }}</span>
              </div>
              <div class="rd-contact">
                <span>手机：{{ resumeData.mobile || '-' }}</span>
                <span>邮箱：{{ resumeData.email || '-' }}</span>
              </div>
            </div>
          </div>
          <div class="rd-title">求职意向</div>
          <div class="rd-grid">
            <div><label>期望岗位</label><span>{{ resumeData.expect_jd || '-' }}</span></div>
            <div><label>期望城市</label><span>{{ resumeData.intention_city || '-' }}</span></div>
            <div><label>期望薪酬</label><span>{{ resumeData.expect_salary ? resumeData.expect_salary + ' K/月' : '-' }}</span></div>
          </div>
          <div class="rd-title">教育经历</div>
          <div v-if="toArr(resumeData.educations).length" class="rd-list">
            <div v-for="(e, i) in toArr(resumeData.educations)" :key="'e' + i" class="rd-item">
              <div class="rd-item-head"><b>{{ e.school || '' }}</b><span>{{ e.major || '' }}</span><span>{{ e.start || '' }} ~ {{ e.end || '' }}</span></div>
              <div class="rd-sub">{{ e.degree || '' }} {{ e.full_time || '' }}</div>
            </div>
          </div>
          <div v-else class="rd-empty">暂无教育经历</div>
          <div class="rd-title">工作经历</div>
          <div v-if="toArr(resumeData.works).length" class="rd-list">
            <div v-for="(w, i) in toArr(resumeData.works)" :key="'w' + i" class="rd-item">
              <div class="rd-item-head"><b>{{ w.company || '' }}</b><span>{{ w.title || '' }}</span><span>{{ w.start || '' }} ~ {{ w.end || '' }}</span></div>
              <div class="rd-desc">{{ w.desc || '' }}</div>
            </div>
          </div>
          <div v-else class="rd-empty">暂无工作经历</div>
          <div class="rd-title">项目经历</div>
          <div v-if="toArr(resumeData.projects).length" class="rd-list">
            <div v-for="(p, i) in toArr(resumeData.projects)" :key="'p' + i" class="rd-item">
              <div class="rd-item-head"><b>{{ p.name || '' }}</b><span>{{ p.role || '' }}</span><span>{{ p.start || '' }} ~ {{ p.end || '' }}</span></div>
              <div class="rd-desc">{{ p.desc || '' }}</div>
            </div>
          </div>
          <div v-else class="rd-empty">暂无项目经历</div>
          <template v-if="resumeFileUrl">
            <div class="rd-title">简历附件</div>
            <a :href="resumeFileUrl" target="_blank">点击查看 / 下载简历附件</a>
          </template>
        </div>
        <a-empty v-else description="该用户暂无简历" />
      </a-spin>
    </a-modal>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { useUserStore } from '/@/store'
import { BASE_URL } from '/@/store/constants'
import {
  listApi as listCommunicationApi,
  createApi as createCommunicationApi
} from '/@/api/index/communication'
import {
  listApi as listTemplateApi,
  createApi as createTemplateApi,
  updateApi as updateTemplateApi,
  removeApi as removeTemplateApi
} from '/@/api/index/chatTemplate'
import { detailApi as jdDetailApi } from '/@/api/index/jd'
import { detailApi as resumeDetailApi } from '/@/api/index/resume'

const props = defineProps({
  role: { type: String, default: 'hr' },
  senderType: { type: String, default: '1' },
  userId: { type: [Number, String], default: null },
  companyId: { type: [Number, String], default: null },
  jdId: { type: [Number, String], default: null },
  myLabel: { type: String, default: '我(HR)' },
  otherLabel: { type: String, default: '求职者' },
  inputPlaceholder: { type: String, default: '输入消息...' },
  showInvite: { type: Boolean, default: false },
  showSendResume: { type: Boolean, default: false },
  sendResumeConfirm: { type: String, default: '确定发送简历?' },
  inviteLabel: { type: String, default: '已邀请发送简历' },
  emptyText: { type: String, default: '请选择一个会话' },
})
const emit = defineEmits(['sent'])

const userStore = useUserStore()
const router = useRouter()

const chatData = ref([])
const chatText = ref('')
const historyRef = ref(null)
const jdInfo = ref(null)
const resumeData = ref(null)
const resumeVisible = ref(false)
const resumeLoading = ref(false)

const templates = ref([])
const templateOpen = ref(false)
const manageVisible = ref(false)
const editingId = ref(null)
const tplForm = ref({ title: '', content: '' })

const conversationReady = computed(() =>
  props.userId !== null && props.userId !== undefined && '' !== props.userId &&
  props.companyId !== null && props.companyId !== undefined && '' !== props.companyId &&
  props.jdId !== null && props.jdId !== undefined && '' !== props.jdId
)

const toArr = (value) => (Array.isArray(value) ? value : [])
const labelTitles = computed(() => {
  const titles = resumeData.value?.label_titles || []
  return Array.isArray(titles) ? titles : []
})
const resumePreviewName = computed(() => resumeData.value?.name || '求职者简历')
const resumeFileUrl = computed(() => {
  const raw = resumeData.value?.raw
  if (!raw) return ''
  const value = String(raw)
  if (/^https?:\/\//.test(value)) return value
  return BASE_URL + '/upload/' + value.replace(/^\/+/, '')
})

const formatTime = (t) => {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 16)
}

onMounted(() => {
  loadTemplates()
  document.addEventListener('click', closeTemplates)
})
onBeforeUnmount(() => document.removeEventListener('click', closeTemplates))

function closeTemplates() {
  templateOpen.value = false
}

function toggleTemplates() {
  templateOpen.value = !templateOpen.value
  if (templateOpen.value) loadTemplates()
}

const loadJdPreview = () => {
  jdInfo.value = null
  if (!props.jdId) return
  jdDetailApi({ id: props.jdId }).then((res) => {
    jdInfo.value = res?.data || null
  }).catch(() => {
    jdInfo.value = null
  })
}

const loadResume = () => {
  resumeData.value = null
  if (!props.userId) return
  resumeLoading.value = true
  resumeDetailApi({ user: props.userId }).then((res) => {
    resumeData.value = res?.data || null
    resumeLoading.value = false
  }).catch(() => {
    resumeData.value = null
    resumeLoading.value = false
  })
}

const openJdDetail = () => {
  if (!props.jdId) return
  const href = router.resolve({ name: 'jdDetail', query: { id: props.jdId } }).href
  window.open(href, '_blank')
}

const openResumeDetail = () => {
  resumeVisible.value = true
  loadResume()
}

const scrollToBottom = () => {
  nextTick(() => {
    const el = historyRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

const loadMessages = () => {
  if (!conversationReady.value) return
  listCommunicationApi({
    userId: props.userId,
    jdId: props.jdId,
    companyId: props.companyId,
  }).then(res => {
    chatData.value = res.data || []
    scrollToBottom()
  }).catch(() => {
    chatData.value = []
  })
}

watch(
  () => [props.userId, props.companyId, props.jdId],
  () => {
    chatText.value = ''
    templateOpen.value = false
    resumeData.value = null
    if (!conversationReady.value) {
      chatData.value = []
      jdInfo.value = null
      return
    }
    loadJdPreview()
    loadMessages()
  },
  { immediate: true }
)

const sendChat = () => {
  const text = chatText.value.trim()
  if (!text) return
  createCommunicationApi({
    user: props.userId,
    company: props.companyId,
    jd: props.jdId,
    sender_type: props.senderType,
    content: text,
  }).then(() => {
    chatText.value = ''
    loadMessages()
    emit('sent')
  }).catch(err => {
    message.warn(err?.msg || '发送失败')
  })
}

const inviteResume = () => {
  createCommunicationApi({
    user: props.userId,
    company: props.companyId,
    jd: props.jdId,
    sender_type: props.senderType,
    content: '[邀请您发送简历]',
    is_resume: true,
  }).then(() => {
    message.success('已邀请求职者发送简历')
    loadMessages()
    emit('sent')
  }).catch(err => {
    message.warn(err?.msg || '邀请失败')
  })
}

const sendResume = () => {
  createCommunicationApi({
    user: props.userId,
    company: props.companyId,
    jd: props.jdId,
    sender_type: props.senderType,
    content: '[已发送简历]',
    is_resume: true,
  }).then(() => {
    message.success('简历已发送')
    loadMessages()
    emit('sent')
  }).catch(err => {
    message.warn(err?.msg || '发送失败')
  })
}

const loadTemplates = () => {
  listTemplateApi({ user: userStore.user_id, role: props.role }).then(res => {
    templates.value = res.data || []
  }).catch(() => {
    templates.value = []
  })
}

const applyTemplate = (t) => {
  const addition = t.content || ''
  if (!addition) return
  chatText.value = chatText.value ? chatText.value + '\n' + addition : addition
  templateOpen.value = false
}

const resetTplForm = () => {
  editingId.value = null
  tplForm.value = { title: '', content: '' }
}

const openManage = () => {
  resetTplForm()
  templateOpen.value = false
  manageVisible.value = true
}

const editTemplate = (t) => {
  editingId.value = t.id
  tplForm.value = { title: t.title || '', content: t.content || '' }
}

const saveTemplate = () => {
  const content = (tplForm.value.content || '').trim()
  if (!content) {
    message.warn('请输入话术内容')
    return
  }
  const payload = { user: userStore.user_id, role: props.role, title: tplForm.value.title, content }
  const req = editingId.value
    ? updateTemplateApi({ id: editingId.value }, payload)
    : createTemplateApi(payload)
  req.then(() => {
    message.success(editingId.value ? '已保存' : '已新增')
    resetTplForm()
    loadTemplates()
  }).catch(err => {
    message.warn(err?.msg || '保存失败')
  })
}

const removeTemplate = (t) => {
  removeTemplateApi({ ids: t.id }).then(() => {
    message.success('已删除')
    loadTemplates()
  }).catch(err => {
    message.warn(err?.msg || '删除失败')
  })
}
</script>

<style scoped lang="less">
.chat-window {
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
  padding: 16px;
  box-sizing: border-box;
}

.chat-jd-preview {
  flex: none;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  margin-bottom: 10px;
  background: #fff;
  border: 1px solid #eef0f3;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  &:hover { border-color: #c7dbf7; background: #f7fbff; }
  .cj-icon {
    flex: none; width: 34px; height: 34px; border-radius: 6px;
    background: #eaf2ff; color: #4684e2; font-size: 14px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
  }
  .cj-main { flex: 1; min-width: 0; }
  .cj-title { font-size: 14px; font-weight: 600; color: #152844; margin-bottom: 4px; }
  .cj-meta { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 12px; color: #7b8794; }
  .cj-link { flex: none; font-size: 12px; color: #4684e2; }
}

.chat-history {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 14px;
  background: #fff;
  border: 1px solid #eef0f3;
  border-radius: 10px;
}

.chat-row {
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
  &.mine { align-items: flex-end; }
  &.other { align-items: flex-start; }
}

.chat-meta {
  font-size: 12px;
  color: #9aa7b3;
  margin-bottom: 5px;
}

.chat-bubble {
  max-width: 78%;
  padding: 10px 14px;
  border-radius: 10px;
  font-size: 14px;
  line-height: 21px;
  white-space: pre-wrap;
  word-break: break-word;
  box-shadow: 0 1px 4px rgba(20, 40, 80, 0.06);
}
.chat-row.mine .chat-bubble {
  background: linear-gradient(135deg, #4684e2, #5a95ec);
  color: #fff;
  border-bottom-right-radius: 3px;
}
.chat-row.other .chat-bubble {
  background: #fff;
  color: #333;
  border: 1px solid #e5e9f0;
  border-bottom-left-radius: 3px;
}

.chat-resume {
  font-size: 12px;
  color: #fa8c16;
  margin-bottom: 5px;
  background: #fff7e6;
  padding: 2px 10px;
  border-radius: 10px;
}

.chat-empty {
  text-align: center;
  color: #a1adc5;
  margin-top: 60px;
  font-size: 14px;
}

.chat-input-box {
  flex: none;
  margin-top: 14px;
  background: #fff;
  border: 1px solid #eef0f3;
  border-radius: 10px;
  padding: 12px;
}
.chat-textarea {
  border: none;
  box-shadow: none;
  resize: none;
  &:focus { box-shadow: none; }
}

.chat-toolbar {
  margin-top: 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.chat-btns {
  flex: none;
  .ant-btn { margin-left: 10px; border-radius: 6px; }
}

.template-area {
  position: relative;
  flex: none;
}
.template-trigger {
  color: #4684e2;
  padding-left: 0;
}

.tpl-popover {
  position: absolute;
  bottom: 34px;
  left: 0;
  width: 320px;
  max-height: 360px;
  background: #fff;
  border: 1px solid #e6ebf2;
  border-radius: 10px;
  box-shadow: 0 8px 24px rgba(20, 40, 80, 0.14);
  z-index: 20;
  overflow: hidden;
}
.tpl-popover-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px 4px;
}
.tpl-title {
  font-size: 14px;
  font-weight: 600;
  color: #152844;
}
.tpl-tip {
  font-size: 12px;
  color: #9aa7b3;
  padding: 0 14px 8px;
}
.tpl-list {
  max-height: 260px;
  overflow-y: auto;
  padding: 0 12px 12px;
}
.tpl-item {
  background: #f7f9fb;
  border: 1px solid #eef0f3;
  border-radius: 8px;
  padding: 8px 12px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.2s;
  &:hover {
    background: #eef4ff;
    border-color: #c7dbf7;
  }
}
.tpl-item-title {
  font-size: 13px;
  font-weight: 600;
  color: #152844;
  margin-bottom: 4px;
}
.tpl-item-content {
  font-size: 12px;
  color: #6f7b8a;
  line-height: 18px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.tpl-empty {
  text-align: center;
  color: #b3bcc6;
  font-size: 13px;
  padding: 20px 10px;
}

.tpl-form-btns {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
.tpl-manage-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #f0f2f5;
}
.tpl-manage-info { min-width: 0; flex: 1; }
.tpl-manage-name {
  font-size: 14px;
  font-weight: 600;
  color: #152844;
}
.tpl-manage-content {
  font-size: 12px;
  color: #6f7b8a;
  line-height: 18px;
  margin-top: 2px;
  word-break: break-all;
}
.tpl-manage-ops {
  flex: none;
  display: flex;
  gap: 12px;
  a { color: #4684e2; cursor: pointer; }
  .danger-link { color: #ff4d4f; }
}

.chat-resume-card {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #fff;
  border: 1px solid #c7dbf7;
  border-radius: 8px;
  padding: 10px 12px;
  cursor: pointer;
  transition: all 0.2s;
  &:hover { background: #f0f6ff; }
  .cr-icon {
    flex: none; width: 30px; height: 30px; border-radius: 50%;
    background: #eaf2ff; color: #4684e2; font-size: 13px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
  }
  .cr-main { flex: 1; min-width: 0; }
  .cr-title { font-size: 13px; font-weight: 600; color: #152844; margin-bottom: 3px; }
  .cr-meta { display: flex; flex-wrap: wrap; gap: 2px 10px; font-size: 12px; color: #7b8794; }
  .cr-link { flex: none; font-size: 12px; color: #4684e2; }
}

.resume-detail {
  font-size: 13px;
  color: #344252;
  .rd-head { display: flex; gap: 16px; margin-bottom: 16px; }
  .rd-avatar { flex: none; background: #eaf2ff; color: #4684e2; font-size: 24px; }
  .rd-info { flex: 1; min-width: 0; }
  .rd-name { font-size: 18px; font-weight: 600; color: #152844; margin-bottom: 6px; }
  .rd-line, .rd-contact { display: flex; flex-wrap: wrap; gap: 4px 14px; color: #7b8794; margin-bottom: 4px; }
  .rd-title { font-size: 14px; font-weight: 600; color: #152844; margin: 16px 0 8px; padding-left: 8px; border-left: 3px solid #4684e2; }
  .rd-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; background: #f7f9fb; padding: 10px 12px; border-radius: 6px; }
  .rd-grid label { display: block; font-size: 12px; color: #9aa7b3; margin-bottom: 2px; }
  .rd-item { padding: 10px 0; border-bottom: 1px dashed #eef0f3; }
  .rd-item-head { display: flex; flex-wrap: wrap; gap: 4px 14px; color: #344252; }
  .rd-item-head span { color: #7b8794; font-size: 12px; }
  .rd-sub, .rd-desc { color: #7b8794; font-size: 12px; line-height: 20px; margin-top: 4px; white-space: pre-wrap; }
  .rd-empty { color: #b3bcc6; padding: 8px 0; }
}
</style>