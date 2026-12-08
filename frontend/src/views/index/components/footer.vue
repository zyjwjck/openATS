<template>
  <footer class="site-footer">
    <nav class="footer-nav">
      <a class="nav-link" @click="openExternal('https://github.com/zyjwjck/openATS')">Github</a>
      <i class="nav-divider"></i>
      <a class="nav-link" @click="router.push('/adminLogin')">管理后台</a>
      <i class="nav-divider"></i>
      <a class="nav-link" @click="openOfficial">企业官网链接</a>
    </nav>
    <p class="footer-meta">
      <span>{{ siteInfo.icp }}</span>
      <span v-if="extraInfo" class="meta-extra">{{ extraInfo }}</span>
    </p>
    <p class="footer-copyright">{{ siteInfo.copyright }}</p>
  </footer>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { getSiteConfigApi } from '/@/api/index/company'

const router = useRouter()

const FALLBACK = {
  icp: '京ICP备12345678号',
  public_security: '京公网安备123456',
  publish_number: '新出发京零字第东123456号',
  credit_code: '统一社会信用代码 123456789',
  copyright: '2022-2023 © 北京代码演示 · All Rights Reserved'
}

const siteInfo = reactive({ ...FALLBACK })
const officialLink = ref('')

const extraInfo = computed(() =>
  [siteInfo.public_security, siteInfo.publish_number, siteInfo.credit_code]
    .filter(Boolean)
    .join('  ')
)

onMounted(async () => {
  try {
    const response = await getSiteConfigApi({})
    const data = (response && response.data) || {}
    Object.assign(siteInfo, {
      icp: data.icp || '',
      public_security: data.public_security || '',
      publish_number: data.publish_number || '',
      credit_code: data.credit_code || '',
      copyright: data.copyright || ''
    })
    officialLink.value = data.official_url || ''
  } catch (error) {
    console.warn('[Footer] 站点信息读取失败，使用默认文案：', error)
  }
})

function openExternal(url: string) {
  window.open(url, '_blank')
}

function openOfficial() {
  if (!officialLink.value) {
    message.warn('管理员尚未配置官网链接')
    return
  }
  window.open(officialLink.value, '_blank')
}
</script>

<style scoped lang="less">
.site-footer {
  max-width: 1108px;
  margin: 0 auto;
  padding: 24px 0 20px 54px;

  .footer-nav {
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    margin: 24px auto 16px;
  }

  .nav-link {
    margin: 0 16px;
    color: #2a4f88;
    cursor: pointer;
    text-decoration: none;
    background-color: transparent;
  }

  .nav-divider {
    width: 1px;
    height: 12px;
    background: #d8dde6;
  }

  .footer-meta,
  .footer-copyright {
    margin-top: 16px;
    padding-left: 63px;
    color: #aeaeae;
    font-size: 12px;
    line-height: 16px;
    text-align: center;
  }

  .meta-extra {
    margin-left: 8px;
  }

  .footer-copyright {
    margin-top: 8px;
    padding-left: 0;
  }
}
</style>
