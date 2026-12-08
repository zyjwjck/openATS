<template>
  <div class="security-panel">
    <div class="panel-heading">帐号安全</div>
    <div class="panel-body">
      <section class="risk-block">
        <div class="row">
          <span class="row-label">账号安全等级</span>
          <span class="row-value risk-wrap">
            <em class="risk-word">低风险</em>
            <progress max="3" value="2" class="risk-bar"></progress>
          </span>
        </div>
        <div class="row">
          <span class="row-label">绑定手机</span>
          <span class="row-value phone-wrap">
            <input class="bare-field" placeholder="请输入手机号" />
            <a-button type="link" @click="onPhoneChange">更换</a-button>
          </span>
        </div>
      </section>

      <section class="pwd-block">
        <div class="row">
          <span class="row-label">当前密码</span>
          <span class="row-value">
            <a-input-password v-model:value="oldPwd" placeholder="输入当前密码" />
          </span>
        </div>
        <div class="row">
          <span class="row-label">新密码</span>
          <span class="row-value">
            <a-input-password v-model:value="newPwd" placeholder="输入新密码" />
          </span>
        </div>
        <div class="row">
          <span class="row-label">确认新密码</span>
          <span class="row-value">
            <a-input-password v-model:value="verifyPwd" placeholder="重复输入密码" />
          </span>
        </div>
        <div class="row">
          <span class="row-label"></span>
          <span class="row-value">
            <a-button type="primary" @click="onSubmitChange">修改密码</a-button>
          </span>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { updateUserPwdApi } from '/@/api/index/user'
import { useUserStore } from '/@/store'

const user = useUserStore()
const oldPwd = ref('')
const newPwd = ref('')
const verifyPwd = ref('')

function onPhoneChange() {
  message.info('功能开发中')
}

async function onSubmitChange() {
  if (!oldPwd.value || !newPwd.value || !verifyPwd.value) {
    message.warn('不能为空')
    return
  }
  if (newPwd.value !== verifyPwd.value) {
    message.warn('密码不一致')
    return
  }

  try {
    await updateUserPwdApi(
      { id: user.user_id },
      {
        password: oldPwd.value,
        newPassword1: newPwd.value,
        newPassword2: verifyPwd.value
      }
    )
    message.success('修改成功')
  } catch (error: any) {
    message.error(error.msg)
  }
}
</script>

<style scoped lang="less">
progress {
  display: block;
  vertical-align: middle;
}

.row {
  display: flex;
  align-items: center;
  margin: 24px 0;
}

.row-label {
  width: 100px;
  color: #152844;
  font-size: 14px;
  font-weight: 600;
}

.row-value {
  display: flex;
  align-items: center;
  gap: 8px;
}

.risk-wrap {
  display: flex;
  align-items: center;
}

.risk-word {
  margin-right: 18px;
  color: #f62a2a;
  font-size: 14px;
  font-style: normal;
  font-weight: 600;
}

.risk-bar {
  overflow: hidden;
  width: 280px;
  height: 8px;
  border-radius: 8px;
  background: #d3dce6;
  color: #f6982a;
}

.bare-field {
  width: 240px;
  height: 40px;
  padding: 0 12px;
  border: none;
  outline: none;
  border-radius: 4px;
  background: #f8fafb;
  color: #5f77a6;
  font-size: 14px;
  line-height: 40px;
}

.phone-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}

.row-value :deep(.ant-input-affix-wrapper) {
  width: 240px;
  border: 1px solid #dfe6f0;
  border-radius: 6px;
  box-shadow: none;
  transition: all 0.2s;

  &:hover {
    border-color: #a9c6f5;
  }
}

.row-value :deep(.ant-input-affix-wrapper-focused) {
  border-color: #4684e2;
  box-shadow: 0 0 0 3px rgba(70, 132, 226, 0.12);
}
</style>