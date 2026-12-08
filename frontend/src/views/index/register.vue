<template>
  <div class="auth-page">
    <div class="login-banner">
      <div class="banner-logo">
        <img :src="logoUrl" alt="logo" />
      </div>
      <h1 class="banner-title">招聘求职平台</h1>
      <p class="banner-sub">海量职位 · 智能匹配 · 高效沟通</p>
      <ul class="banner-list">
        <li>企业发布岗位，精准触达优质人才</li>
        <li>求职者一键投递，实时跟踪进度</li>
        <li>站内即时沟通，面试进程全掌握</li>
      </ul>
      <div class="banner-foot">{{ siteCopyright }}</div>
    </div>
    <div class="login-form-panel">
      <div class="login-card">
        <div class="form-head">
          <h2>注册新账号</h2>
          <p>创建账号，开启求职或招聘之旅</p>
        </div>
        <div class="mail-login" type="register">
          <div class="role-switch">
            <label
              class="role-tab"
              v-for="option in roleOptions"
              :key="option.value"
              :class="{ active: signupState.jd_role === option.value }"
            >
              <input type="radio" v-model="signupState.jd_role" :value="option.value" />
              {{ option.label }}
            </label>
          </div>
          <div class="common-input" v-for="field in credentialFields" :key="field.key">
            <img :src="field.icon" class="left-icon">
            <div class="input-view">
              <input
                :placeholder="field.placeholder"
                v-model="signupState[field.key]"
                :type="field.type"
                class="input"
              >
            </div>
          </div>
          <div class="next-btn-view">
            <button class="next-btn" @click="submitRegistration">注册</button>
            <PrivacyConsent ref="privacyConsentRef" v-model="privacyAgreed" :policy-text="privacyText" />
          </div>
        </div>
        <div class="operation">
          <a @click="goLogin" class="forget-pwd">已有账号？立即登录</a>
          <a class="forget-pwd" @click="handleForgotPassword">忘记密码？</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import LogoIcon from '/@/assets/images/logo.png'
import { getSiteConfigApi } from '/@/api/index/company'
import { BASE_URL } from '/@/store/constants'
import { userRegisterApi } from '/@/api/index/user'
import PrivacyConsent from '/@/views/components/privacy-consent.vue'
import { DEFAULT_PRIVACY_POLICY, PRIVACY_POLICY_VERSION } from '/@/views/components/privacy-policy'
import { credentialFields, roleOptions } from './register-fields'

const router = useRouter()

const siteCopyright = ref('2022-2023 © 北京代码演示')
const logoUrl = ref<string>(LogoIcon)
onMounted(() => {
  getSiteConfigApi({}).then(res => {
    const d = (res && res.data) || {}
    siteCopyright.value = d.copyright || ''
    if (d.logo) {
      logoUrl.value = /^https?:\/\//.test(d.logo)
        ? d.logo
        : BASE_URL + (d.logo.startsWith('/') ? d.logo : '/upload/' + d.logo)
    }
  }).catch((err) => {
    console.warn('[Register] 站点信息读取失败，使用默认版权文案：', err)
  })
})

const signupState = reactive({
  username: '',
  password: '',
  repassword: '',
  jd_role: '0'
})
const privacyAgreed = ref(false)
const privacyText = ref(DEFAULT_PRIVACY_POLICY)
const privacyConsentRef = ref<{ openPolicy: () => void } | null>(null)

function goLogin() {
  router.push({ name: 'login' })
}

function handleForgotPassword() {
  message.info('当前系统暂未开放自助找回密码，请联系管理员重置，或登录后在个人设置中修改密码')
}

async function submitRegistration() {
  if (!signupState.username || !signupState.password || !signupState.repassword) {
    message.warn('不能为空！')
    return
  }
  if (signupState.password !== signupState.repassword) {
    message.warn('两次密码不一致！')
    return
  }
  if (!privacyAgreed.value) {
    privacyConsentRef.value?.openPolicy()
    return
  }

  try {
    await userRegisterApi({
      ...signupState,
      privacy_agreed: privacyAgreed.value,
      privacy_version: PRIVACY_POLICY_VERSION,
    })
    message.success('注册成功！')
    await router.push({ name: 'login' })
  } catch (error: any) {
    message.error(error.msg || '注册失败')
  }
}
</script>
<style scoped lang="less">
.auth-page {
  display: flex;
  height: 100vh;
  width: 100%;
  min-height: 600px;
  background: #fff;

  .login-banner {
    flex: 1;
    max-width: 52%;
    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
    color: #fff;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 0 80px;
    position: relative;
    overflow: hidden;

    .banner-logo img {
      width: 60px;
      height: 60px;
      border-radius: 14px;
      background: #fff;
      padding: 6px;
      box-sizing: border-box;
    }
    .banner-title {
      font-size: 34px;
      font-weight: 700;
      margin: 26px 0 12px;
      letter-spacing: 2px;
    }
    .banner-sub {
      font-size: 16px;
      opacity: 0.9;
      margin: 0 0 40px;
    }
    .banner-list {
      list-style: none;
      padding: 0;
      margin: 0;

      li {
        font-size: 15px;
        line-height: 2.6;
        opacity: 0.92;
        position: relative;
        padding-left: 22px;

        &::before {
          content: '';
          position: absolute;
          left: 0;
          top: 50%;
          transform: translateY(-50%);
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #4fd1c5;
        }
      }
    }
    .banner-foot {
      position: absolute;
      bottom: 26px;
      left: 80px;
      font-size: 12px;
      opacity: 0.6;
    }
  }

  .login-form-panel {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #f7f9fc;

    .login-card {
      width: 380px;
      padding: 40px 36px;
      background: #fff;
      border-radius: 14px;
      box-shadow: 0 10px 40px rgba(21, 40, 68, 0.12);

      .form-head {
        h2 {
          font-size: 24px;
          color: #152844;
          margin: 0 0 8px;
        }
        p {
          font-size: 14px;
          color: #6f6f6f;
          margin: 0 0 28px;
        }
      }
      .common-input {
        display: flex;
        align-items: center;
        border: 1px solid #cedce4;
        border-radius: 8px;
        padding: 0 14px;
        height: 46px;
        margin-bottom: 18px;
        transition: border-color 0.2s, box-shadow 0.2s;

        &:focus-within {
          border-color: #4684e2;
          box-shadow: 0 0 0 3px rgba(70, 132, 226, 0.12);
        }
        .left-icon {
          width: 20px;
          margin-right: 10px;
        }
        .input-view {
          flex: 1;

          .input {
            width: 100%;
            border: none;
            outline: none;
            font-size: 14px;
            color: #1e1e1e;
            height: 44px;
            background: transparent;

            &::placeholder {
              color: #a1adc5;
            }
          }
        }
      }
      .role-switch {
        display: flex;
        gap: 4px;
        padding: 4px;
        margin-bottom: 24px;
        border-radius: 10px;
        background: #eef2f8;

        .role-tab {
          position: relative;
          flex: 1;
          padding: 9px 0;
          border-radius: 7px;
          color: #6b7a90;
          font-size: 14px;
          font-weight: 500;
          text-align: center;
          cursor: pointer;
          user-select: none;
          transition: color 0.2s, background 0.2s, box-shadow 0.2s;

          input {
            position: absolute;
            width: 0;
            height: 0;
            opacity: 0;
          }

          &.active {
            background: #fff;
            color: #4684e2;
            box-shadow: 0 2px 8px rgba(21, 40, 68, 0.1);
          }
        }
      }
      .next-btn-view {
        display: flex;
        flex-direction: column;
        gap: 12px;
        align-items: flex-start;
      }
      .next-btn {
        width: 100%;
        height: 46px;
        border: none;
        border-radius: 8px;
        background: #4684e2;
        color: #fff;
        font-size: 16px;
        font-weight: 500;
        cursor: pointer;
        margin-top: 14px;
        transition: background 0.2s;

        &:hover {
          background: #3a72c9;
        }
      }
      .operation {
        display: flex;
        justify-content: space-between;
        margin-top: 16px;
      }
      .forget-pwd {
        color: #4684e2;
        font-size: 13px;
        cursor: pointer;
      }
    }
  }
}

@media (max-width: 860px) {
  .auth-page {
    .login-banner {
      display: none;
    }
  }
}
</style>
