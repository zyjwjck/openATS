import { onMounted, ref } from 'vue'
import { getSiteConfigApi } from '/@/api/index/company'
import { BASE_URL } from '/@/store/constants'
import defaultLogo from '/@/assets/images/logo.png'

/**
 * 站点 Logo：优先使用后台配置，未配置时回退到项目自带默认 logo。
 * 返回响应式 ref，组件挂载后自动加载配置。
 */
export function useSiteLogo() {
  const logoUrl = ref<string>(defaultLogo)

  onMounted(() => {
    getSiteConfigApi({}).then((res: any) => {
      const configured = res?.data?.logo
      if (!configured) return
      if (/^https?:\/\//.test(configured)) {
        logoUrl.value = configured
      } else {
        logoUrl.value = BASE_URL + (configured.startsWith('/') ? configured : '/upload/' + configured)
      }
    }).catch(() => {
      logoUrl.value = defaultLogo
    })
  })

  return { logoUrl }
}
