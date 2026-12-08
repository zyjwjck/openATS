/** 会话恢复插件：启动时把本地存储中的身份信息回填到用户仓库。 */
import { useUserStore } from '/@/store'
import { sessionFieldMap } from './session-fields'

export default function restoreSession() {
  const userStore = useUserStore()
  userStore.$patch((state) => {
    Object.entries(sessionFieldMap).forEach(([field, storageKey]) => {
      state[field] = localStorage.getItem(storageKey)
    })
  })
}
