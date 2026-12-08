<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import CrudPage from './components/crud-page.vue'
import { useTabQuery } from '/@/composables/use-tab-query'
import * as companyApi from '/@/api/admin/company'
import { applySiteHead, siteHeadDefaults } from '/@/core/site-head'
import { BASE_URL } from '/@/store/constants'
import originalLogo from '/@/assets/images/logo.png'
import { DEFAULT_PRIVACY_POLICY } from '/@/views/components/privacy-policy'

const LOGO_MAX_BYTES = 2 * 1024 * 1024
const LOGO_ALLOWED = ['png', 'jpg', 'jpeg', 'webp', 'svg']

const api = {
  list: companyApi.listApi,
  create: companyApi.createApi,
  update: companyApi.updateApi,
  remove: companyApi.deleteApi,
}

const columns: any[] = [
  { title: 'ID', dataIndex: 'id', width: 70 },
  { title: '公司名称', dataIndex: 'title', width: 180 },
  { title: 'Logo', dataIndex: 'logo', render: 'image', width: 90 },
  { title: '规模', dataIndex: 'guimo', width: 110 },
  { title: '行业', dataIndex: 'hangye', width: 120 },
  { title: '所在地', dataIndex: 'location', width: 120 },
  { title: '官网链接', dataIndex: 'website', render: 'ellipsis', width: 200 },
]

const fields: any[] = [
  { label: '公司名称', name: 'title', required: true },
  { label: '公司规模', name: 'guimo' },
  { label: '所属行业', name: 'hangye' },
  { label: '所在地', name: 'location' },
  { label: '官网链接', name: 'website', placeholder: '如 https://www.example.com（选填）' },
  { label: '公司简介', name: 'description', type: 'textarea', span: 24 },
  { label: '公司 Logo', name: 'logo', type: 'file', span: 24 },
]

const tabPane = useTabQuery(['list', 'config'], 'list')
const siteConfigSaving = ref(false)
const privacyOpen = ref(false)
const privacySaving = ref(false)
const privacyEditing = ref(false)

const siteConfig = reactive({
  site_title: '',
  site_description: '',
  site_keywords: '',
  theme_color: '',
  official_url: '',
  icp: '',
  public_security: '',
  publish_number: '',
  credit_code: '',
  copyright: '',
  logo: '',
})

const privacyText = ref(DEFAULT_PRIVACY_POLICY)
const privacySavingText = ref('')

const logoPreview = computed(() => {
  if (!siteConfig.logo) return originalLogo
  if (/^https?:\/\//.test(siteConfig.logo)) return siteConfig.logo
  return BASE_URL + (siteConfig.logo.startsWith('/') ? siteConfig.logo : '/upload/' + siteConfig.logo)
})

const loadSiteConfig = async () => {
  try {
    const res = await companyApi.getSiteConfigApi({})
    const d = (res && res.data) || {}
    siteConfig.site_title = d.site_title || siteHeadDefaults.site_title
    siteConfig.site_description = d.site_description || siteHeadDefaults.site_description
    siteConfig.site_keywords = d.site_keywords || siteHeadDefaults.site_keywords
    siteConfig.theme_color = d.theme_color || siteHeadDefaults.theme_color
    siteConfig.official_url = d.official_url || ''
    siteConfig.icp = d.icp || ''
    siteConfig.public_security = d.public_security || ''
    siteConfig.publish_number = d.publish_number || ''
    siteConfig.credit_code = d.credit_code || ''
    siteConfig.copyright = d.copyright || ''
    siteConfig.logo = d.logo || ''
  } catch {
    // 保持空值，使用占位提示
  }
}

onMounted(loadSiteConfig)

const handleLogoChange = async (e: Event) => {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return

  const ext = file.name.split('.').pop()?.toLowerCase() || ''
  if (!LOGO_ALLOWED.includes(ext)) {
    message.error('Logo 仅支持 png/jpg/jpeg/webp/svg 格式')
    return
  }
  if (file.size > LOGO_MAX_BYTES) {
    message.error('Logo 大小不能超过 2MB')
    return
  }

  const form = new FormData()
  form.append('file', file)
  try {
    const res = await companyApi.uploadLogoApi(form)
    siteConfig.logo = res?.data?.url || ''
    message.success('Logo 已上传，点击保存后生效')
  } catch (err: any) {
    message.error(err?.msg || 'Logo 上传失败')
  }
}

const saveSiteConfig = async () => {
  siteConfigSaving.value = true
  try {
    const res = await companyApi.saveSiteConfigApi({ ...siteConfig })
    applySiteHead(res?.data || siteConfig)
    message.success('站点信息已保存')
  } catch (err: any) {
    message.warn(err?.msg || '保存失败')
  } finally {
    siteConfigSaving.value = false
  }
}

const openPrivacyPolicy = () => {
  privacyOpen.value = true
  privacyEditing.value = false
  privacySavingText.value = ''
}

const savePrivacy = async () => {
  privacySaving.value = true
  try {
    privacySavingText.value = privacyText.value
    message.success('隐私协议已保存')
    privacyOpen.value = false
  } catch (err: any) {
    message.warn(err?.msg || '保存失败')
  } finally {
    privacySaving.value = false
  }
}
</script>

<template>
  <a-tabs v-model:activeKey="tabPane" class="company-manage">
    <a-tab-pane key="list" tab="成员公司列表管理">
      <CrudPage title="公司管理" :api="api" :columns="columns" :fields="fields" grid>
      </CrudPage>
    </a-tab-pane>

    <a-tab-pane key="config" tab="网站信息管理配置">
      <div class="site-config-card">
        <a-button class="config-btn privacy-link" @click="openPrivacyPolicy">查看/编辑隐私协议</a-button>

        <a-form layout="vertical" class="site-form">
          <div class="form-row">
            <a-form-item label="站点标题（浏览器标签标题）">
              <a-input v-model:value="siteConfig.site_title" placeholder="如 XX集团招聘网站" />
            </a-form-item>
            <a-form-item label="站点关键词">
              <a-input v-model:value="siteConfig.site_keywords" placeholder="如 招聘,求职,岗位,简历,人岗匹配" />
            </a-form-item>
          </div>
          <a-form-item label="站点描述">
            <a-textarea v-model:value="siteConfig.site_description" :rows="2" placeholder="如 XX集团招聘求职平台——智能匹配、高效沟通。" />
          </a-form-item>
          <div class="form-row">
            <a-form-item label="站点 Logo（同时作为浏览器图标，未上传时使用系统默认 logo）">
              <div class="logo-upload-row">
                <img :src="logoPreview" alt="站点 Logo 预览" class="logo-preview" />
                <div class="logo-upload-actions">
                  <input
                    type="file"
                    accept=".png,.jpg,.jpeg,.webp,.svg"
                    @change="handleLogoChange"
                  />
                  <div class="logo-tip">支持 png/jpg/jpeg/webp/svg，大小不超过 2MB</div>
                  <a v-if="siteConfig.logo" @click="siteConfig.logo = ''">恢复默认 logo</a>
                </div>
              </div>
            </a-form-item>
            <a-form-item label="主题色">
              <a-input v-model:value="siteConfig.theme_color" placeholder="如 #152844" />
            </a-form-item>
          </div>
          <a-form-item label="官网链接（前台底部「官网链接」的跳转地址）">
            <a-input v-model:value="siteConfig.official_url" placeholder="如 https://www.example.com" />
          </a-form-item>
          <div class="form-row">
            <a-form-item label="ICP 备案号">
              <a-input v-model:value="siteConfig.icp" placeholder="如 粤ICP备87587578号" />
            </a-form-item>
            <a-form-item label="公安备案号">
              <a-input v-model:value="siteConfig.public_security" placeholder="如 粤公网安备13626" />
            </a-form-item>
          </div>
          <div class="form-row three-col">
            <a-form-item label="出版号">
              <a-input v-model:value="siteConfig.publish_number" placeholder="如 openATSXXXX" />
            </a-form-item>
            <a-form-item label="统一社会信用代码">
              <a-input v-model:value="siteConfig.credit_code" placeholder="如 567567889889" />
            </a-form-item>
            <a-form-item label="版权文案（页脚与登录页底部展示）">
              <a-input v-model:value="siteConfig.copyright" placeholder="如 2026-2027 © XXXXX · All Rights Reserved" />
            </a-form-item>
          </div>
          <div class="privacy-row">
            <span>隐私协议：</span>
            <a-button type="link" class="privacy-link" @click="openPrivacyPolicy">查看/编辑隐私协议</a-button>
          </div>
          <a-form-item>
            <a-button type="primary" :loading="siteConfigSaving" @click="saveSiteConfig">保存配置</a-button>
          </a-form-item>
        </a-form>

        <a-modal
          v-model:visible="privacyOpen"
          title="隐私协议"
          :confirm-loading="privacySaving"
          ok-text="保存"
          cancel-text="取消"
          @ok="savePrivacy"
        >
          <a-textarea
            v-model:value="privacyText"
            :rows="22"
            placeholder="点击「查看/编辑隐私协议」查看并编辑本内容"
          />
        </a-modal>
      </div>
    </a-tab-pane>
  </a-tabs>
</template>

<style scoped lang="less">
.company-manage {
  .site-config-card {
    padding: 16px 0;
  }

  .site-form {
    width: 100%;
  }

  .form-row {
    display: flex;
    gap: 16px;
    margin-bottom: 16px;

    .a-form-item {
      flex: 1;
      margin-bottom: 0;
    }
  }

  .form-row.three-col {
    gap: 12px;
  }

  .privacy-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 16px;
    font-size: 13px;

    .privacy-link {
      margin-left: 0;
      color: #1677ff;
      font-size: 13px;
    }
  }

  .config-btn {
    margin-bottom: 16px;
    border: none;
  }

  .privacy-link {
    margin-left: 0;
    color: #1677ff;
  }

  .logo-upload-row {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .logo-preview {
    width: 96px;
    height: 40px;
    object-fit: contain;
    border: 1px solid #e8e8e8;
    border-radius: 4px;
    background: #fafafa;
  }

  .logo-upload-actions {
    display: flex;
    flex-direction: column;
    gap: 6px;

    a {
      color: #1677ff;
      cursor: pointer;
    }
  }

  .logo-tip {
    color: #999;
    font-size: 12px;
  }
}
</style>