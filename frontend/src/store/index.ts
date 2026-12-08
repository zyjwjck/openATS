import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
import { useAppStore } from './modules/app'
import { useUserStore } from './modules/user'

const buildAtsPinia = () => {
  const store = createPinia()
  store.use(piniaPluginPersistedstate)
  return store
}

const atsPinia = buildAtsPinia()

export default atsPinia
export { useAppStore, useUserStore }