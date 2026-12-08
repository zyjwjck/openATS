<template>
  <div class="profile-page">
    <PageHeader title="设置" />

    <a-spin :spinning="pageLoading" style="min-height: 200px">
      <div class="profile-card">
        <section class="profile-row avatar-row">
          <span class="row-label">头像</span>
          <div class="row-control avatar-control">
            <div class="avatar-frame">
              <img :src="avatarSrc" alt="用户头像" class="avatar">
            </div>
            <div class="avatar-actions">
              <a-upload
                name="file"
                accept="image/*"
                :multiple="false"
                :show-upload-list="false"
                :before-upload="beforeUpload"
              >
                <a-button size="small" type="primary">更换头像</a-button>
              </a-upload>
              <p class="tip">支持 GIF / PNG / JPEG / WebP，小于 4 MB，建议使用正方形图片</p>
            </div>
          </div>
        </section>

        <section v-for="field in textFields" :key="field.key" class="profile-row">
          <span class="row-label">{{ field.label }}</span>
          <div class="row-control">
            <input
              v-model="form[field.key]"
              type="text"
              class="text-input"
              :placeholder="field.placeholder"
              :maxlength="field.maxlength"
            >
            <p v-if="field.tip" class="tip">{{ field.tip }}</p>
          </div>
        </section>

        <section class="profile-row">
          <span class="row-label">手机号</span>
          <div class="row-control inline-control">
            <input
              ref="mobileInput"
              v-model="form.mobile"
              type="text"
              class="text-input compact"
              placeholder="请输入手机号"
              maxlength="100"
            >
            <a-button type="link" class="link-action" @click="focusMobile">
              {{ form.mobile ? '改绑手机' : '绑定手机' }}
            </a-button>
          </div>
        </section>

        <section class="profile-row">
          <span class="row-label">个人简介</span>
          <div class="row-control">
            <textarea
              v-model="form.description"
              class="intro-input"
              placeholder="请输入简介"
              maxlength="200"
            />
            <p class="tip">限制 200 字以内</p>
          </div>
        </section>

        <section class="profile-row">
          <span class="row-label">密码</span>
          <div class="row-control">
            <a-button type="primary" shape="round" @click="openPasswordModal">修改密码</a-button>
            <p class="tip">当前密码输入框右侧图标可查看或隐藏已输入内容</p>
          </div>
        </section>

        <section class="profile-row">
          <span class="row-label">账号安全等级</span>
          <div class="row-control inline-control security-level">
            <strong class="risk-text">低风险</strong>
            <a-progress :percent="66" :show-info="false" stroke-color="#f6982a" class="risk-meter" />
          </div>
        </section>

        <div class="profile-actions">
          <a-button type="primary" shape="round" :loading="saving" @click="submit">保存</a-button>
        </div>
      </div>
    </a-spin>

    <a-modal
      v-model:visible="passwordModalVisible"
      title="修改密码"
      :footer="null"
      width="480px"
      @cancel="resetPasswordForm"
    >
      <div class="password-form">
        <div class="password-row">
          <span class="field-label">当前密码</span>
          <a-input-password v-model:value="currentPwd" placeholder="输入当前密码" />
        </div>
        <div class="password-row">
          <span class="field-label">新密码</span>
          <a-input-password v-model:value="freshPwd" placeholder="输入新密码" />
        </div>
        <div class="password-row">
          <span class="field-label">确认新密码</span>
          <a-input-password v-model:value="confirmPwd" placeholder="重复输入密码" />
        </div>
        <p class="password-tip">当前密码为不可逆加密存储，无法查看原始密码；输入框右侧图标可查看或隐藏已输入内容。</p>
        <div class="password-actions">
          <a-button type="primary" :loading="passwordLoading" @click="changePassword">确认修改</a-button>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { message } from 'ant-design-vue'
import { detailApi, updateUserInfoApi, updateUserPwdApi } from '/@/api/index/user'
import { BASE_URL } from '/@/store/constants'
import { useUserStore } from '/@/store'
import AvatarIcon from '/@/assets/images/avatar.jpg'
import PageHeader from '/@/views/index/components/page-header.vue'

const TEXT_FIELDS = [
  { key: 'nickname', label: '昵称', placeholder: '请输入昵称', maxlength: 20, tip: '支持中英文，长度不能超过 20 个字符' },
  { key: 'email', label: '邮箱', placeholder: '请输入邮箱', maxlength: 100, tip: '' }
]
const PROFILE_KEYS = ['nickname', 'email', 'mobile', 'description']
const IMAGE_EXTENSIONS = {
  'image/jpeg': 'jpg',
  'image/png': 'png',
  'image/gif': 'gif',
  'image/webp': 'webp'
}
const MAX_AVATAR_SIZE = 4 * 1024 * 1024
const NORMALIZED_BASE_URL = BASE_URL.replace(/\/$/, '')

const userStore = useUserStore()

const pageLoading = ref(false)
const saving = ref(false)
const mobileInput = ref(null)
const passwordModalVisible = ref(false)
const passwordLoading = ref(false)
const currentPwd = ref('')
const freshPwd = ref('')
const confirmPwd = ref('')
const textFields = TEXT_FIELDS

let avatarObjectUrl = ''

const createEmptyProfile = () => ({
  avatar: '',
  avatarFile: undefined,
  nickname: '',
  email: '',
  mobile: '',
  description: ''
})

const form = reactive(createEmptyProfile())

const avatarSrc = computed(() => {
  if (!form.avatar) return AvatarIcon
  return normalizeAssetUrl(form.avatar)
})

function normalizeAssetUrl(value) {
  const source = String(value)
  if (/^(https?:|blob:|data:)/i.test(source)) return source
  if (source.startsWith('/')) return `${NORMALIZED_BASE_URL}${source}`
  const relative = source.replace(/^\.?\//, '').replace(/^upload\//, '')
  return `${NORMALIZED_BASE_URL}/upload/${relative}`
}

function resolveErrorMessage(error, fallback) {
  return error?.msg || error?.response?.data?.msg || error?.message || fallback
}

async function loadUserInfo() {
  if (!userStore.user_id) {
    message.warning('登录状态已失效，请重新登录')
    return
  }

  pageLoading.value = true
  try {
    const response = await detailApi({ id: userStore.user_id })
    Object.assign(form, createEmptyProfile(), response?.data || {})
  } catch (error) {
    message.error(resolveErrorMessage(error, '获取用户信息失败'))
  } finally {
    pageLoading.value = false
  }
}

function beforeUpload(file) {
  if (!file.type.startsWith('image/')) {
    message.warning('请选择图片文件')
    return false
  }
  if (file.size > MAX_AVATAR_SIZE) {
    message.warning('图片大小不能超过 4 MB')
    return false
  }

  if (avatarObjectUrl) URL.revokeObjectURL(avatarObjectUrl)
  const extension = IMAGE_EXTENSIONS[file.type] || 'png'
  const renamedFile = new File([file], `${Date.now()}.${extension}`, { type: file.type })
  form.avatarFile = renamedFile
  avatarObjectUrl = URL.createObjectURL(file)
  form.avatar = avatarObjectUrl
  return false
}

function validateProfile() {
  const mobile = String(form.mobile ?? '').trim()
  const email = String(form.email ?? '').trim()

  if (mobile && !/^\+?[\d\s-]{6,20}$/.test(mobile)) {
    message.warning('请输入有效的手机号')
    return false
  }
  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    message.warning('请输入有效的邮箱地址')
    return false
  }
  return true
}

function buildProfileFormData() {
  const data = new FormData()
  if (form.avatarFile) data.append('avatar', form.avatarFile)
  PROFILE_KEYS.forEach((key) => {
    data.append(key, String(form[key] ?? '').trim())
  })
  return data
}

async function submit() {
  if (!validateProfile()) return

  saving.value = true
  try {
    await updateUserInfoApi({ id: userStore.user_id }, buildProfileFormData())
    message.success('保存成功')
    await loadUserInfo()
  } catch (error) {
    message.error(resolveErrorMessage(error, '保存失败'))
  } finally {
    saving.value = false
  }
}

function focusMobile() {
  mobileInput.value?.focus()
  message.info(form.mobile ? '请输入新手机号后点击保存' : '请输入手机号后点击保存')
}

function resetPasswordForm() {
  currentPwd.value = ''
  freshPwd.value = ''
  confirmPwd.value = ''
}

function openPasswordModal() {
  resetPasswordForm()
  passwordModalVisible.value = true
}

async function changePassword() {
  if (!currentPwd.value || !freshPwd.value || !confirmPwd.value) {
    message.warning('请填写完整密码信息')
    return
  }
  if (freshPwd.value !== confirmPwd.value) {
    message.warning('两次输入的新密码不一致')
    return
  }

  passwordLoading.value = true
  try {
    await updateUserPwdApi(
      { id: userStore.user_id },
      {
        password: currentPwd.value,
        newPassword1: freshPwd.value,
        newPassword2: confirmPwd.value
      }
    )
    message.success('修改成功')
    passwordModalVisible.value = false
    resetPasswordForm()
  } catch (error) {
    message.error(resolveErrorMessage(error, '修改密码失败'))
  } finally {
    passwordLoading.value = false
  }
}

onMounted(loadUserInfo)

onBeforeUnmount(() => {
  if (avatarObjectUrl) URL.revokeObjectURL(avatarObjectUrl)
})
</script>

<style scoped lang="less">
.profile-page {
  flex: 1;
}

.profile-row {
  display: flex;
  align-items: center;
  margin: 24px 0;
}

.row-label {
  flex: none;
  width: 100px;
  color: #152844;
  font-size: 14px;
  font-weight: 600;
}

.row-control {
  flex: 1;
  min-width: 0;
}

.inline-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.text-input,
.intro-input {
  box-sizing: border-box;
  width: 400px;
  max-width: 100%;
  border: none;
  outline: none;
  background: #f8fafb;
  border-radius: 4px;
  color: #152844;
  font-size: 14px;
  padding: 0 12px;
}

.text-input {
  height: 40px;
}

.text-input.compact {
  width: 260px;
}

.intro-input {
  display: block;
  width: 100%;
  height: 82px;
  padding: 8px 12px;
  line-height: 22px;
  resize: none;
}

.tip {
  margin: 4px 0 0;
  color: #6f6f6f;
  font-size: 12px;
  line-height: 16px;
}

.avatar-control {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-frame {
  flex: none;
  width: 96px;
  height: 96px;
  padding: 3px;
  border-radius: 50%;
  background: linear-gradient(135deg, #91caff, #2f54eb);
  box-shadow: 0 4px 14px rgba(47, 84, 235, 0.16);
}

.avatar {
  display: block;
  width: 100%;
  height: 100%;
  border: 3px solid #fff;
  border-radius: 50%;
  object-fit: cover;
  background: #f5f7fa;
}

.avatar-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.avatar-actions .tip {
  max-width: 420px;
  margin: 0;
  color: #8a94a6;
  line-height: 18px;
}

.link-action {
  padding: 0;
}

.security-level {
  gap: 18px;
}

.risk-text {
  color: #f62a2a;
  font-size: 14px;
}

.risk-meter {
  width: 280px;
  max-width: 100%;
}

.profile-actions {
  margin: 32px 0 0 100px;
}

.password-row {
  display: flex;
  align-items: center;
  margin: 18px 0;
}

.field-label {
  flex: none;
  width: 92px;
  color: #152844;
  font-size: 14px;
  font-weight: 600;
}

.password-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 18px;
}

.password-tip {
  margin: 12px 0 0;
  color: #8a94a6;
  font-size: 12px;
  line-height: 18px;
}

:deep(.ant-input-affix-wrapper) {
  width: 320px;
}
</style>
