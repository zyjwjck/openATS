import type { AppState } from './types'

type AppContext = {
  $patch: (patch: Partial<AppState>) => void
  theme: string
}

/** 更新界面设置。 */
export function updateSettings(this: AppContext, patch: Partial<AppState>) {
  this.$patch(patch)
}

/** 切换明暗主题，并同步到根元素类名。 */
export function toggleTheme(this: AppContext, enabled: boolean) {
  this.theme = enabled ? 'dark' : 'light'
  const htmlRoot = document.documentElement
  if (enabled) {
    htmlRoot.classList.add('dark')
  } else {
    htmlRoot.classList.remove('dark')
  }
}
