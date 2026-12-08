<template>
  <div class="notify-sheet">
    <div class="sheet-heading">消息推送设置</div>
    <div class="sheet-body">
      <form class="notify-form" @submit.prevent="persistSettings">
        <div class="group-heading">邮件通知</div>
        <label class="notify-row">
          <span class="row-caption">推送邮箱</span>
          <span class="row-field">
            <input v-model="notifyEmail" type="text" class="mail-input input-dom" placeholder="请输入邮箱" />
          </span>
        </label>
        <label class="notify-row">
          <span class="row-caption">接受邮件消息</span>
          <span class="row-field">
            <a-switch v-model:checked="mailEnabled" />
          </span>
        </label>
        <template v-if="isHrRole">
          <div class="group-heading automation-heading">自动化设置</div>
          <label class="notify-row">
            <span class="row-caption">简历投递通知</span>
            <span class="row-field">
              <a-select v-model:value="deliveryAlertMode" :options="deliveryAlertOptions" style="width: 400px" placeholder="请选择通知方式" />
            </span>
          </label>
          <p class="row-hint"> 设置为「全部简历投递」时，每收到一份简历投递即通知；「仅高匹配度超60%」会在 AI 人岗匹配完成后，匹配度达到 60% 及以上时通知；默认「全部不通知」。 </p>
        </template>
        <button type="submit" class="save submit-btn">保存</button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { useUserStore } from '/@/store'
import { detailApi, updateUserInfoApi } from '/@/api/index/user'

const account = useUserStore()
const isHrRole = computed(() => account.jd_role === '1')
const notifyEmail = ref('')
const mailEnabled = ref(false)
const deliveryAlertMode = ref('off')
const deliveryAlertOptions = [
  { value: 'all', label: '全部简历投递' },
  { value: 'high', label: '仅高匹配度超60%' },
  { value: 'off', label: '全部不通知' },
]
const emailPattern = /^[a-zA-Z0-9][a-zA-Z0-9_]+\@[a-zA-Z0-9]+\.[a-zA-Z]{2,5}(\.[a-zA-Z]{2,5})*$/i

const loadNotifyDetail = async () => {
  try {
    const res = await detailApi({ id: account.user_id })
    if (res.data) {
      notifyEmail.value = res.data.push_email || ''
      mailEnabled.value = !!res.data.push_switch
      deliveryAlertMode.value = res.data.resume_push_mode || 'off'
    }
  } catch (err) {
    console.error(err)
  }
}

const persistSettings = async () => {
  if ((mailEnabled.value || notifyEmail.value) && !emailPattern.test(notifyEmail.value)) {
    message.warn('请输入正确的邮箱格式')
    return
  }
  const data = new FormData()
  data.append('push_email', notifyEmail.value)
  data.append('push_switch', mailEnabled.value ? 'true' : 'false')
  if (isHrRole.value) data.append('resume_push_mode', deliveryAlertMode.value)
  try {
    await updateUserInfoApi({ id: account.user_id }, data)
    await loadNotifyDetail()
    message.success('保存成功')
  } catch (err) {
    console.error(err)
  }
}

onMounted(loadNotifyDetail)
</script>

<style scoped>
.notify-sheet {
  background: #fff;
  border-radius: 10px;
  padding: 20px 24px;
}
.sheet-heading {
  font-size: 18px;
  font-weight: 600;
  color: #152844;
  margin-bottom: 20px;
}
.group-heading {
  font-size: 15px;
  font-weight: 600;
  color: #152844;
  margin: 16px 0 12px;
}
.automation-heading {
  margin-top: 28px;
}
.notify-row {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}
.row-caption {
  width: 140px;
  flex: none;
  font-size: 14px;
  color: #444;
}
.row-field {
  flex: 1;
}
.mail-input {
  width: 400px;
  height: 34px;
  padding: 0 12px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  outline: none;
}
.row-hint {
  font-size: 12px;
  color: #999;
  line-height: 1.6;
  margin: 4px 0 0 140px;
}
.save {
  margin-top: 16px;
  margin-left: 140px;
  padding: 0 28px;
  height: 36px;
  border: 0;
  border-radius: 4px;
  background: #1772f6;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}
</style>