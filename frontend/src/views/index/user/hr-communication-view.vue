<template>
  <PageCard>
    <PageHeader title="沟通记录" :subtitle="`${conversations.length} 个会话`" />
    <div class="communication-layout">
    <div class="conversation-pane">
      <div class="conversation-list">
        <a-spin :spinning="loading" style="display: block; min-height: 200px;">
          <div
            v-for="c in conversations"
            :key="c.key"
            class="conv-item"
            :class="{ active: c.key === selectedKey }"
            @click="selectConversation(c)"
          >
            <div class="conv-avatar">{{ (c.user_name || '求').charAt(0).toUpperCase() }}</div>
            <div class="conv-main">
              <div class="conv-head">
                <div class="conv-meta">
                  <span class="conv-tag">求职者</span>
                  <b class="conv-user">{{ c.user_name || '未知求职者' }}</b>
                  <span class="conv-divider">·</span>
                  <span class="conv-tag jd">岗位</span>
                  <span class="conv-jd">{{ c.jd_title || '未知岗位' }}</span>
                  <span v-if="c.company_title" class="conv-company">{{ c.company_title }}</span>
                </div>
                <span class="conv-count">{{ c.count }} 条消息</span>
                <span class="conv-time">{{ formatTime(c.lastTime) }}</span>
              </div>
              <div class="conv-last">
                <span class="conv-last-role">{{ c.lastSenderType === '1' ? '我' : '求职者' }}：</span>{{ c.lastText || '暂无消息' }}
              </div>
            </div>
          </div>
          <a-empty v-if="!conversations.length" description="暂无沟通记录" style="margin-top: 100px;" />
        </a-spin>
      </div>
    </div>

    <div class="chat-pane">
      <ChatWindow
        role="hr"
        sender-type="1"
        :user-id="current.userId"
        :company-id="current.companyId"
        :jd-id="current.jdId"
        my-label="我(HR)"
        other-label="求职者"
        input-placeholder="输入消息，回复求职者..."
        :show-invite="true"
        :show-send-resume="false"
        invite-label="已邀请发送简历"
        @sent="loadCompanyComms"
      />
    </div>
    </div>
  </PageCard>
</template>

<script setup>
import { message } from 'ant-design-vue'
import { computed, onMounted, ref } from 'vue'
import { listUserCompanyApi } from '/@/api/index/company'
import { listByCompanyApi } from '/@/api/index/communication'
import ChatWindow from '/@/views/index/user/components/chat-window.vue'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'
import { useUserStore } from '/@/store'

const userStore = useUserStore()

const loading = ref(false)
const companyId = ref('')
const allComms = ref([])
const selectedKey = ref('')
const current = ref({ userId: null, companyId: null, jdId: null })

const messagePreview = (m) => {
  if (m.is_resume) return m.sender_type === '1' ? '📎 已邀请发送简历' : '📎 简历已发送'
  return m.content || ''
}

const conversations = computed(() => {
  const map = {}
  allComms.value.forEach(m => {
    const key = m.jd + '_' + m.user
    if (!map[key]) {
      map[key] = {
        key,
        jd: m.jd,
        user: m.user,
        company: m.company,
        jd_title: m.jd_title,
        company_title: m.company_title,
        user_name: m.user_name,
        lastText: messagePreview(m),
        lastSenderType: m.sender_type,
        lastTime: m.create_time,
        count: 0,
      }
    }
    const item = map[key]
    item.count += 1
    if (m.create_time > item.lastTime) {
      item.lastText = messagePreview(m)
      item.lastSenderType = m.sender_type
      item.lastTime = m.create_time
    }
  })
  return Object.values(map).sort((a, b) => (a.lastTime < b.lastTime ? 1 : -1))
})

onMounted(() => {
  loadCompany()
})

const loadCompany = () => {
  loading.value = true
  listUserCompanyApi({ userId: userStore.user_id }).then(res => {
    if (res.data && res.data.length > 0) {
      companyId.value = res.data[0].id
      loadCompanyComms()
    } else {
      message.warn('请完善公司资料')
      loading.value = false
    }
  }).catch(() => {
    loading.value = false
  })
}

const loadCompanyComms = () => {
  if (!companyId.value) return
  listByCompanyApi({ companyId: companyId.value }).then(res => {
    allComms.value = res.data || []
    loading.value = false
    keepSelection()
  }).catch(() => {
    loading.value = false
  })
}

const keepSelection = () => {
  const list = conversations.value
  if (!list.length) {
    selectedKey.value = ''
    current.value = { userId: null, companyId: null, jdId: null }
    return
  }
  const matched = list.find(item => item.key === selectedKey.value)
  applySelection(matched || list[0])
}

const selectConversation = (c) => {
  applySelection(c)
}

const applySelection = (c) => {
  selectedKey.value = c.key
  current.value = {
    userId: c.user,
    companyId: c.company || companyId.value,
    jdId: c.jd
  }
}

const formatTime = (t) => {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 16)
}
</script>

<style scoped lang="less">
.communication-layout {
  display: flex;
  gap: 0;
  height: calc(100vh - 270px);
  min-height: 400px;
}

.conversation-pane {
  width: 400px;
  flex: none;
  display: flex;
  flex-direction: column;
  background: #fff;
  border: 1px solid #e5e9f0;
  border-right: 1px solid #e5e9f0;
  border-radius: 10px 0 0 10px;
  overflow: hidden;
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
}

.chat-pane {
  flex: 1;
  min-width: 0;
  background: #fff;
  border: 1px solid #e5e9f0;
  border-left: 0;
  border-radius: 0 10px 10px 0;
  overflow: hidden;
}

.conv-item {
  display: flex;
  gap: 12px;
  padding: 14px 16px;
  border-bottom: 1px solid #f2f4f7;
  cursor: pointer;
  transition: background .2s;

  &:hover {
    background: #eef4ff;
  }

  &.active {
    background: #e8f1ff;
    border-left: 3px solid #4684e2;
    padding-left: 13px;
  }
}

.conv-avatar {
  flex: none;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #e8f3ff;
  color: #1772f6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 600;
}

.conv-main {
  flex: 1;
  min-width: 0;
}

.conv-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.conv-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  flex: 1;
  min-width: 0;
  overflow: hidden;
  white-space: nowrap;
}

.conv-divider {
  color: #c9d2dd;
}

.conv-tag {
  flex: none;
  padding: 1px 6px;
  border-radius: 4px;
  background: #f0f5ff;
  color: #4684e2;
  font-size: 12px;
  line-height: 18px;

  &.jd {
    background: #f6ffed;
    color: #52c41a;
  }
}

.conv-user {
  color: #152844;
  font-size: 15px;
  flex: none;
}

.conv-jd {
  color: #152844;
  font-size: 14px;
  font-weight: 600;
  flex: none;
}

.conv-company {
  color: #8a94a6;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conv-count,
.conv-time {
  color: #a1adc5;
  font-size: 12px;
  flex: none;
}

.conv-last {
  color: #484848;
  font-size: 14px;
  line-height: 20px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conv-last-role {
  color: #8a94a6;
}
</style>
