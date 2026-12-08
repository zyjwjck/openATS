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
            <div class="conv-avatar">{{ (c.company_title || '企').charAt(0).toUpperCase() }}</div>
            <div class="conv-main">
              <div class="conv-head">
                <div class="conv-meta">
                  <span class="conv-tag">招聘方</span>
                  <b class="conv-company">{{ c.company_title || '未知公司' }}</b>
                  <span class="conv-divider">·</span>
                  <span class="conv-tag jd">岗位</span>
                  <span class="conv-jd">{{ c.jd_title || '未知岗位' }}</span>
                </div>
                <span class="conv-count">{{ c.count }} 条消息</span>
                <span class="conv-time">{{ formatTime(c.lastTime) }}</span>
              </div>
              <div class="conv-jd-meta" v-if="c.location || c.work_expe || c.education || c.jd_type || c.classification_title || (c.recruit_type_titles && c.recruit_type_titles.length)">
                <span v-if="c.location">{{ c.location }}</span>
                <span v-if="c.work_expe">{{ c.work_expe }}</span>
                <span v-if="c.education">{{ c.education }}</span>
                <span v-if="c.jd_type" class="cls jd-type">{{ c.jd_type }}</span>
                <span v-if="c.classification_title" class="cls">{{ c.classification_title }}</span>
                <span v-for="rt in (c.recruit_type_titles || [])" :key="rt" class="cls recruit-type">{{ rt }}</span>
              </div>
              <div class="conv-last">
                <span class="conv-last-role">{{ c.lastSenderType === '0' ? '我' : 'HR' }}：</span>{{ c.lastText || '暂无消息' }}
              </div>
            </div>
          </div>
          <a-empty v-if="!conversations.length" description="暂无沟通记录" style="margin-top: 100px;" />
        </a-spin>
      </div>
    </div>

    <div class="chat-pane">
      <ChatWindow
        role="jobseeker"
        sender-type="0"
        :user-id="userStore.user_id"
        :company-id="current.companyId"
        :jd-id="current.jdId"
        my-label="我"
        other-label="HR"
        input-placeholder="输入消息，与HR沟通..."
        :show-invite="false"
        :show-send-resume="true"
        :invite-label="'HR 邀请您发送简历'"
        @sent="loadUserComms"
      />
    </div>
    </div>
  </PageCard>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { listByUserApi } from '/@/api/index/communication'
import ChatWindow from '/@/views/index/user/components/chat-window.vue'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'
import { useUserStore } from '/@/store'

const userStore = useUserStore()

const loading = ref(false)
const allComms = ref([])
const selectedKey = ref('')
const current = ref({ companyId: null, jdId: null })

const messagePreview = (m) => {
  if (m.is_resume) return m.sender_type === '1' ? '📎 HR 邀请您发送简历' : '📎 简历已发送'
  return m.content || ''
}

// 按 公司 + 岗位 聚合当前求职者的会话
const conversations = computed(() => {
  const map = {}
  allComms.value.forEach(m => {
    const key = m.company + '_' + m.jd
    if (!map[key]) {
      map[key] = {
        key,
        company: m.company,
        jd: m.jd,
        company_title: m.company_title,
        jd_title: m.jd_title,
        location: m.location || '',
        work_expe: m.work_expe || '',
        education: m.education || '',
        jd_type: m.jd_type || '',
        classification_title: m.classification_title || '',
        recruit_type_titles: m.recruit_type_titles || [],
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
  loadUserComms()
})

const loadUserComms = () => {
  const userId = userStore.user_id
  if (!userId) {
    loading.value = false
    return
  }
  loading.value = true
  listByUserApi({ userId }).then(res => {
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
    current.value = { companyId: null, jdId: null }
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
  current.value = { companyId: c.company, jdId: c.jd }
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

.conv-company {
  color: #4684e2;
  font-size: 15px;
  font-weight: 600;
  flex: none;
}

.conv-jd {
  color: #152844;
  font-size: 14px;
  font-weight: 600;
  flex: none;
}

.conv-count,
.conv-time {
  color: #a1adc5;
  font-size: 12px;
  flex: none;
}

.conv-jd-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 10px;
  margin-bottom: 6px;
  font-size: 12px;
  color: #666;

  .cls {
    color: #4684e2;
    background: #eef4ff;
    padding: 1px 6px;
    border-radius: 3px;
  }

  .jd-type {
    background: #fff4e6 !important;
    color: #fa8c16 !important;
    border: 1px solid #ffd591 !important;
  }

  .recruit-type {
    background: #f6ffed !important;
    color: #52c41a !important;
    border: 1px solid #b7eb8f !important;
  }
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
