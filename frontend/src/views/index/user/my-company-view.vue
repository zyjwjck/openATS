<template>
  <PageCard>
    <PageHeader title="公司资料" />
    <a-spin :spinning="profileLoading" style="min-height: 200px;">
      <div class="profile-sheet">
        <div class="profile-body">
          <ProfileLogoField
            label="公司 Logo"
            action-label="更换 Logo"
            :preview-url="companyState.form.logoUrl"
            :default-image="LogoIcon"
            @file="onLogoSelected"
          />
          <ProfileFormField
            v-for="field in fieldDefinitions"
            :key="field.key"
            v-model="companyState.form[field.key]"
            :field="field"
          />
          <a-button type="primary" shape="round" class="sheet-offset" @click="saveProfile()">保存</a-button>
        </div>
      </div>
    </a-spin>
  </PageCard>
</template>

<script setup>
import {message} from "ant-design-vue";
import {listUserCompanyApi, createApi, updateApi} from '/@/api/index/company'
import {BASE_URL} from "/@/store/constants";
import {useUserStore} from "/@/store";
import LogoIcon from '/@/assets/images/avatar.jpg'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'
import ProfileFormField from '/@/views/index/components/profile-form-field.vue'
import ProfileLogoField from '/@/views/index/components/profile-logo-field.vue'

const router = useRouter();
const userStore = useUserStore();

const fieldDefinitions = [
  { key: 'title', label: '公司名称', placeholder: '请输入', maxLength: 20, tip: '支持中英文，长度不能超过 20 个字符' },
  { key: 'location', label: '地点', placeholder: '请输入', maxLength: 100, webInput: true },
  { key: 'hangye', label: '行业', placeholder: '请输入', maxLength: 100, webInput: true },
  { key: 'guimo', label: '规模', placeholder: '请输入', maxLength: 100, webInput: true },
  { key: 'website', label: '官网链接', placeholder: '如 https://www.example.com（选填）', maxLength: 500, webInput: true, tip: '公司官网地址，前台展示用' },
  { key: 'description', label: '简介', placeholder: '请输入简介', maxLength: 200, multiline: true, tip: '限制200字以内' }
]

const profileLoading = ref(false)
const companyState = reactive({
  form: Object.fromEntries([
    'id', 'logoUrl', 'logoFile', 'nickname', 'email', 'mobile', 'description',
  ].map(k => [k, undefined]))
})

onMounted(()=>{
  loadCompanyProfile()
})

let logoObjectUrl = ''

const onLogoSelected = (file) => {
  if (!file.type.startsWith('image/')) {
    message.warning('请选择图片文件')
    return false
  }
  if (file.size > 4 * 1024 * 1024) {
    message.warning('图片大小不能超过 4 MB')
    return false
  }
  if (logoObjectUrl) URL.revokeObjectURL(logoObjectUrl)
  const extMap = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/gif': 'gif', 'image/webp': 'webp' }
  const ext = extMap[file.type] || 'png'
  const fileName = `${Date.now()}.${ext}`
  const copyFile = new File([file], fileName, { type: file.type })
  companyState.form.logoFile = copyFile
  logoObjectUrl = URL.createObjectURL(file)
  companyState.form.logoUrl = logoObjectUrl
  return false
}

onBeforeUnmount(() => {
  if (logoObjectUrl) URL.revokeObjectURL(logoObjectUrl)
})

const loadCompanyProfile = () => {
  profileLoading.value = true
  const userId = userStore.user_id
  listUserCompanyApi({userId: userId}).then(res => {
    if (res.data && res.data.length > 0) {
      companyState.form = res.data[0]
      const stored = companyState.form.logo
      if (stored) {
        companyState.form.logoUrl = /^(https?:|data:|blob:)/i.test(stored)
          ? stored
          : BASE_URL + (stored.startsWith('/') ? stored : '/upload/' + stored)
      }
    }
    profileLoading.value = false
  }).catch(err => {
    console.log(err)
    profileLoading.value = false
  })
}

const saveProfile = () => {
  const payload = new FormData()
  const userId = userStore.user_id
  if (userId) {
    payload.append('user', userId)
  }
  if (companyState.form.logoFile) {
    payload.append('logo', companyState.form.logoFile)
  }
  fieldDefinitions.forEach(({ key }) => {
    const value = companyState.form[key]
    if (value) payload.append(key, value)
  })

  if (companyState.form.id) {
    updateApi({ id: companyState.form.id }, payload).then(() => {
      message.success('保存成功')
      loadCompanyProfile()
    }).catch(err => {
      console.log(err)
    })
  } else {
    createApi(payload).then(() => {
      loadCompanyProfile()
    }).catch(err => {
      console.log(err)
    })
  }
}

</script>

<style scoped lang="less">
.profile-sheet {
  min-width: 0;

  .profile-body {
    --profile-label-width: 100px;
    --profile-item-align: center;

    .sheet-offset {
      margin-left: var(--profile-label-width);
    }
  }
}

@media (max-width: 700px) {
  .profile-sheet .profile-body {
    --profile-label-width: 76px;
    --profile-item-align: flex-start;
  }
}
</style>