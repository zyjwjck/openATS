/**
 * 应用启动器：集中装配全局插件后挂载根组件。
 * 插件按依赖顺序注册，路由与状态需在会话恢复之前就绪。
 */
import { createApp } from 'vue'
import type { App as VueApp, Plugin } from 'vue'
import App from './App.vue'
import router from './router'
import piniaStore from './store'
import sessionRestore from './core/session-restore'
import { applySiteHead } from './core/site-head'
import { getSiteConfigApi } from '/@/api/index/company'

import 'ant-design-vue/es/message/style/css.js'
import '/@/styles/reset.less'
import '/@/styles/index.less'

const globalPlugins: Plugin[] = [router, piniaStore, sessionRestore]

function installPlugins(instance: VueApp): void {
  globalPlugins.forEach((plugin) => instance.use(plugin))
}

const atsApp = createApp(App)
installPlugins(atsApp)
atsApp.mount('#app')

getSiteConfigApi({}).then((res: any) => {
  applySiteHead(res?.data || {})
}).catch(() => {
  applySiteHead({})
})
