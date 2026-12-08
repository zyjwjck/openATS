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
          <h2>账号登录</h2>
          <p>欢迎回来，请登录您的账号</p>
        </div>
        <form class="mail-login" @submit.prevent="handleLogin">
          <div class="role-switch">
            <label class="role-tab" :class="{ active: loginState.form.loginType === 'seeker' }">
              <input type="radio" v-model="loginState.form.loginType" value="seeker" @change="clearError" />
              求职者
            </label>
            <label class="role-tab" :class="{ active: loginState.form.loginType === 'hr' }">
              <input type="radio" v-model="loginState.form.loginType" value="hr" @change="clearError" />
              企业HR
            </label>
          </div>
          <div class="common-input">
            <img :src="MailIcon" class="left-icon">
            <div class="input-view">
              <input
                v-model="loginState.form.username"
                type="text"
                autocomplete="username"
                placeholder="请输入注册邮箱"
                class="input"
                @input="clearError"
              >
            </div>
          </div>
          <div class="common-input">
            <img :src="PwdIcon" class="left-icon">
            <div class="input-view">
              <input
                v-model="loginState.form.password"
                type="password"
                autocomplete="current-password"
                placeholder="请输入密码"
                class="input"
                @input="clearError"
              >
            </div>
          </div>
          <div v-if="errorMessage" class="login-error" role="alert" aria-live="assertive">
            {{ errorMessage }}
          </div>
          <div class="next-btn-view">
            <button type="submit" class="next-btn" :disabled="loading">
              {{ loading ? '登录中...' : '登录' }}
            </button>
            <PrivacyConsent ref="privacyConsentRef" v-model="privacyAgreed" :policy-text="privacyText" />
          </div>
        </form>
        <div class="operation">
          <a @click="handleCreateUser" class="forget-pwd">注册新帐号</a>
          <a class="forget-pwd" @click="handleForgotPassword">忘记密码？</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import {useUserStore} from '/@/store';
import {message} from "ant-design-vue";
import { useSiteLogo } from '/@/composables/use-site-logo'
import PrivacyConsent from '/@/views/components/privacy-consent.vue'
import { DEFAULT_PRIVACY_POLICY, PRIVACY_POLICY_VERSION } from '/@/views/components/privacy-policy'
const { logoUrl } = useSiteLogo();
import MailIcon from '/@/assets/images/mail-icon.svg';
import PwdIcon from '/@/assets/images/pwd-icon.svg';
import { onMounted, reactive, ref } from 'vue';
import { getSiteConfigApi } from '/@/api/index/company';

const router = useRouter();
const userStore = useUserStore();
const loading = ref(false);
const errorMessage = ref('');
const privacyText = ref(DEFAULT_PRIVACY_POLICY);
const privacyAgreed = ref(false);
const privacyConsentRef = ref<{ openPolicy: () => void } | null>(null);

const siteCopyright = ref('2022-2023 © 北京代码演示')
onMounted(() => {
  getSiteConfigApi({}).then(res => {
    const d = (res && res.data) || {}
    siteCopyright.value = d.copyright || ''
  }).catch((err) => {
    console.warn('[Login] 站点信息读取失败，使用默认版权文案：', err)
  })
})

const loginState = reactive({
  form: {
    username: '',
    password: '',
    loginType: 'seeker'
  }
})

const clearError = () => {
  errorMessage.value = ''
}

const handleLogin = async () => {
  clearError()
  const username = loginState.form.username.trim()
  const password = loginState.form.password

  if (!username) {
    errorMessage.value = '请输入注册邮箱'
    message.warning(errorMessage.value)
    return
  }
  if (!password) {
    errorMessage.value = '请输入密码'
    message.warning(errorMessage.value)
    return
  }

  if (!privacyAgreed.value) {
    privacyConsentRef.value?.openPolicy()
    return
  }

  loading.value = true
  try {
    const response = await userStore.login({
      username,
      password,
      privacy_agreed: privacyAgreed.value,
      privacy_version: PRIVACY_POLICY_VERSION,
    })
    if (response?.code !== 0) {
      throw new Error(response?.msg || '登录失败')
    }

    if (loginState.form.loginType === 'hr') {
      if (userStore.jd_role === '1') {
        message.success('登录成功！')
        router.push({ name: 'myJdList' })
      } else {
        errorMessage.value = '当前账号不是企业账号，已为你跳转至求职首页'
        message.warning(errorMessage.value)
        router.push({ name: 'portal' })
      }
    } else {
      message.success('登录成功！')
      router.push({ name: 'portal' })
    }
  } catch (err: any) {
    errorMessage.value = err?.msg || err?.response?.data?.msg || err?.message || '登录失败，请稍后重试'
    message.error(errorMessage.value)
  } finally {
    loading.value = false
  }
}

const handleCreateUser = () => {
  router.push({name:'register'})
}

const handleForgotPassword = () => {
  message.info('当前系统暂未开放自助找回密码，请联系管理员重置，或登录后在个人设置中修改密码')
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
        .input-label {
          width: 42px;
          font-size: 14px;
          color: #6f6f6f;
          flex-shrink: 0;
        }
        input {
          flex: 1;
          border: none;
          outline: none;
          font-size: 14px;
          height: 44px;
          background: transparent;

          &::placeholder {
            color: #a1adc5;
          }
        }
      }
      .login-error {
        margin: -4px 0 12px;
        padding: 10px 12px;
        border: 1px solid #ffccc7;
        border-radius: 8px;
        background: #fff2f0;
        color: #cf1322;
        font-size: 13px;
        line-height: 1.5;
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
        &:disabled {
          opacity: 0.6;
          cursor: wait;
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
      .back-link {
        display: block;
        margin-top: 20px;
        text-align: center;
        font-size: 13px;
        color: #4684e2;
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