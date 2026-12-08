<template>
  <PageCard>
    <PageHeader title="我的投递" :subtitle="`共 ${submitData.length} 条投递记录`" />
    <a-spin :spinning="loading" style="min-height: 200px;">
      <div class="list-content">
        <div class="submit-item" v-for="(item, index) in submitData" :key="index">
          <div class="pi-head">
            <div class="pi-jd">
              <span class="pi-label">投递岗位</span>
              <span class="pi-value strong">{{item.jd_title || '-'}}</span>
              <span v-if="item.company_title" class="pi-company">{{item.company_title}}</span>
            </div>
            <div class="pi-status">
              <span class="pi-label">简历处理状态</span>
              <a-tag :color="statusColor(item.resume_status_title)">{{item.resume_status_title || '待处理'}}</a-tag>
            </div>
          </div>
          <div class="pi-body">
            <div class="pi-fields">
              <div class="pi-field">
                <span class="pi-label">投递时间</span>
                <span class="pi-value">{{item.create_time || '-'}}</span>
              </div>
              <div v-if="item.company_title" class="pi-field">
                <span class="pi-label">招聘公司</span>
                <span class="pi-value">{{item.company_title}}</span>
              </div>
            </div>
            <div class="pi-actions">
              <a-button size="small" class="pi-chat-btn" @click="openChat(item)">沟通</a-button>
              <a class="pi-link" @click="handleDetail(item.jd)">查看岗位详情</a>
            </div>
          </div>
        </div>
        <template v-if="!submitData || submitData.length <= 0">
          <a-empty style="width: 100%;margin-top: 200px;"/>
        </template>
      </div>
    </a-spin>

    <!-- 沟通弹窗（求职者视角，公共组件含话术模板） -->
    <ChatModal
      v-model:visible="chatVisible"
      :title="chatTitle"
      role="jobseeker"
      sender-type="0"
      :user-id="userStore.user_id"
      :company-id="chatCurrent && chatCurrent.company"
      :jd-id="chatCurrent && chatCurrent.jd"
      my-label="我"
      other-label="HR"
      input-placeholder="输入消息，与HR沟通..."
      :show-invite="false"
      invite-label="HR 邀请您发送简历"
    />
  </PageCard>
</template>

<script setup>
import {message} from "ant-design-vue";
import {listUserSubmitApi} from '/@/api/index/submit'
import ChatModal from '/@/views/index/user/components/chat-modal.vue'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'
import {BASE_URL} from "/@/store/constants";
import {useUserStore} from "/@/store";

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();

const loading = ref(false)
const submitData = ref([])
const orderStatus = ref('')

// 沟通弹窗（求职者视角）
const chatVisible = ref(false)
const chatCurrent = ref(null)

onMounted(()=>{
  getList()
})


const getList= ()=> {
  const userId = userStore.user_id
  if (!userId) {
    message.warn('请先登录后再查看我的投递')
    return
  }
  loading.value = true
  listUserSubmitApi({userId: userId}).then(res => {
    submitData.value = res.data || []
    loading.value = false
  }).catch(err => {
    console.log(err)
    submitData.value = []
    message.error('投递记录加载失败')
    loading.value = false
  })
}
const handleDetail =(jdId) =>{
  // 跳转新页面
  let text = router.resolve({name: 'jdDetail', query: {id: jdId}})
  window.open(text.href, '_blank')
}

const statusColor =(title) =>{
  const t = title || ''
  if (t.indexOf('淘汰') > -1) return 'red'
  if (t.indexOf('offer') > -1 || t.indexOf('Offer') > -1) return 'gold'
  if (t.indexOf('入职') > -1) return 'green'
  if (t.indexOf('面试') > -1) return 'blue'
  return 'default'
}

// ===== 沟通弹窗（求职者视角）=====
const chatTitle = computed(() => {
  if (!chatCurrent.value) return '沟通'
  return '沟通 - ' + (chatCurrent.value.jd_title || '岗位')
})

const openChat = (item) => {
  if (!item.jd || !item.company) {
    message.warn('该投递缺少岗位或公司信息')
    return
  }
  chatCurrent.value = item
  chatVisible.value = true
}

</script>
<style scoped lang="less">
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

  .pi-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .pi-jd {
    display: flex;
    align-items: baseline;
    gap: 8px;
    min-width: 0;
  }

  .pi-label {
    color: #9aa7b3;
    font-size: 13px;
    flex: none;
  }

  .pi-company {
    color: #4684e2;
    font-size: 13px;
    margin-left: 4px;
  }

  .pi-value {
    color: #4d4d4d;
    font-size: 14px;
    word-break: break-all;

    &.strong {
      color: #152844;
      font-weight: 600;
      font-size: 15px;
    }
  }

  .pi-status {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: none;
  }

  .pi-body {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px dashed #eef1f6;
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
  }

  .pi-link {
    color: #4684e2;
    cursor: pointer;
    font-size: 14px;
    flex: none;

    &:hover {
      text-decoration: underline;
    }
  }
}

.submit-item:first-child {
  margin-top: 16px;
}

.pi-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: none;
  .pi-chat-btn {
    border-radius: 4px;
  }
}

</style>
