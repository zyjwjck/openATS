<template>
  <a-modal
    v-model:visible="visibleModel"
    :title="title"
    :footer="null"
    :width="960"
    :bodyStyle="{ padding: 0 }"
    class="chat-modal-wrap"
  >
    <ChatWindow
      :role="role"
      :sender-type="senderType"
      :user-id="userId"
      :company-id="companyId"
      :jd-id="jdId"
      :my-label="myLabel"
      :other-label="otherLabel"
      :input-placeholder="inputPlaceholder"
      :show-invite="showInvite"
      :show-send-resume="showSendResume"
      :send-resume-confirm="sendResumeConfirm"
      :invite-label="inviteLabel"
      @sent="emit('sent')"
    />
  </a-modal>
</template>

<script setup>
import { computed, watch } from 'vue'
import ChatWindow from '/@/views/index/user/components/chat-window.vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  title: { type: String, default: '沟通' },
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
})
const emit = defineEmits(['update:visible', 'sent'])

const visibleModel = computed({
  get: () => props.visible,
  set: (v) => emit('update:visible', v),
})
</script>

<style scoped lang="less">
:deep(.chat-modal-wrap .ant-modal-body) {
  padding: 0;
}

.chat-modal-wrap :deep(.chat-window) {
  height: 560px;
}
</style>