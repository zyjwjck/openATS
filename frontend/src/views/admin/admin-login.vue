<script setup lang="ts">
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { loginApi } from '/@/api/admin/usermanage'
import { ADMIN_USER_AVATAR, ADMIN_USER_ID, ADMIN_USER_NAME, ADMIN_USER_TOKEN, BASE_URL } from '/@/store/constants'
import { DEFAULT_PRIVACY_POLICY } from '/@/views/components/privacy-policy'
import LogoIcon from '/@/assets/images/logo.png'
import { getSiteConfigApi } from '/@/api/index/company'

const router = useRouter()
const loading = ref(false)
const form = reactive({ username: 'admin123', password: '' })
const siteCopyright = ref('2022-2023 © 北京代码演示')
const logoUrl = ref<string>(LogoIcon)
const privacyOpen = ref(false)
const privacyText = ref(DEFAULT_PRIVACY_POLICY)
const privacyAgreed = ref(false)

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
    console.warn('[AdminLogin] 站点信息读取失败，使用默认版权文案：', err)
  })
})

const openPrivacyPolicy = () => {
  privacyOpen.value = true
  privacyAgreed.value = false
}

const handleLogin = () => {
  if (!form.username || !form.password) {
    message.warn('请输入账号和密码')
    return
  }
  if (!privacyAgreed.value) {
    privacyOpen.value = true
    message.warning('请先阅读并同意隐私协议')
    return
  }

  loading.value = true
  loginApi({ username: form.username, password: form.password })
    .then((res: any) => {
      const data = res.data
      localStorage.setItem(ADMIN_USER_TOKEN, data.admin_token)
      localStorage.setItem(ADMIN_USER_ID, String(data.id))
      localStorage.setItem(ADMIN_USER_NAME, data.username || '')
      localStorage.setItem(ADMIN_USER_AVATAR, data.avatar || '')
      message.success('登录成功')
      router.push('/admin/dashboard')
    })
    .catch((err: any) => {
      message.warn(err?.msg || '登录失败')
    })
    .finally(() => {
      loading.value = false
    })
}
</script>

<template>
  <div class="login-wrapper">
    <div class="login-banner">
      <div class="banner-logo">
        <img :src="logoUrl" alt="logo" />
      </div>
      <h1 class="banner-title">运营管理后台</h1>
      <p class="banner-sub">平台数据 · 内容审核 · 招聘监管</p>
      <ul class="banner-list">
        <li>职位 / 公司 / 简历 审核管理</li>
        <li>评论与用户 秩序维护</li>
        <li>分类标签 统一配置</li>
      </ul>
      <div class="banner-foot">{{ siteCopyright }}</div>
    </div>
    <div class="login-form-panel">
      <div class="login-card">
        <div class="form-head">
          <h2>管理员登录</h2>
          <p>请输入管理员账号密码</p>
        </div>
        <form @submit.prevent="handleLogin">
          <div class="common-input">
            <span class="input-label">账号</span>
            <input v-model="form.username" type="text" autocomplete="username" placeholder="请输入账号" />
          </div>
          <div class="common-input">
            <span class="input-label">密码</span>
            <input v-model="form.password" type="password" autocomplete="current-password" placeholder="请输入密码" />
          </div>
          <div class="next-btn-view">
            <button type="submit" class="next-btn" :disabled="loading">
              {{ loading ? '登录中...' : '登录' }}
            </button>
            <a-checkbox class="privacy-checkbox">
              <span>我已阅读并同意</span>
              <a @click.stop="openPrivacyPolicy">隐私协议</a>
              <span>，使用本平台即视为同意上述协议</span>
            </a-checkbox>
          </div>
        </form>
        <a href="/zhaopin" class="back-link">返回前台</a>
      </div>
    </div>

    <a-modal
      v-model:visible="privacyOpen"
      title="隐私协议"
      width="640px"
      :footer="null"
      @cancel="privacyAgreed = true"
    >
      <div class="privacy-modal-body">
        <a-textarea
          v-model:value="privacyText"
          :rows="20"
          placeholder="请阅读以下隐私协议"
        />
      </div>
      <template #footer>
        <div class="privacy-modal-footer">
          <a-checkbox v-model="privacyAgreed">我已阅读并同意</a-checkbox>
          <a class="privacy-agree-link" @click="privacyAgreed = true">隐私协议</a>
          <span class="privacy-policy-version">版本 2026-01</span>
        </div>
      </template>
    </a-modal>
  </div>
</template>

<style scoped lang="less">
.login-wrapper {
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
      .next-btn-view {
        display: flex;
        flex-direction: column;
        gap: 12px;
        align-items: stretch;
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
      .privacy-checkbox {
        color: #1e1e1e;
        font-size: 13px;
        line-height: 1.5;
        display: flex;
        align-items: center;
        gap: 4px;
        flex-wrap: wrap;
      }
      .privacy-checkbox a {
        color: #4684e2;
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

.privacy-modal-body {
  max-height: 400px;
  overflow-y: auto;
}

.privacy-modal-footer {
  display: flex;
  align-items: center;
  gap: 8px;
}

.privacy-agree-link {
  color: #4684e2;
  cursor: pointer;
  font-weight: 500;
}

.privacy-policy-version {
  color: #999;
  font-size: 12px;
  margin-left: 8px;
}

@media (max-width: 860px) {
  .login-wrapper {
    .login-banner {
      display: none;
    }
  }
}
</style>