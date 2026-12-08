import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

/**
 * 将当前 tab 与 URL 查询参数 ?tab= 双向同步。
 * 切换 tab 时使用 replace，避免污染浏览器历史记录。
 */
export function useTabQuery<T extends string>(validTabs: readonly T[], defaultTab: T) {
  const route = useRoute()
  const router = useRouter()
  const queryKey = 'tab'

  const resolveTab = (): T => {
    const value = route.query[queryKey]
    return typeof value === 'string' && (validTabs as readonly string[]).includes(value)
      ? (value as T)
      : defaultTab
  }

  const activeTab = ref<T>(resolveTab())

  // 非法 tab 参数会回退到默认 tab，同步修正 URL，避免地址与内容不一致
  const rawTab = route.query[queryKey]
  if (typeof rawTab === 'string' && rawTab !== activeTab.value) {
    router.replace({ query: { ...route.query, [queryKey]: activeTab.value } })
  }

  watch(
    () => route.query[queryKey],
    () => {
      const next = resolveTab()
      if (activeTab.value !== next) activeTab.value = next
    },
  )

  watch(activeTab, (value) => {
    if (route.query[queryKey] !== value) {
      router.replace({ query: { ...route.query, [queryKey]: value } })
    }
  })

  return activeTab
}
