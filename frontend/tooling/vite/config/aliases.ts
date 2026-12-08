import { resolve } from 'path'
import type { AliasOptions } from 'vite'

/** 统一声明路径别名，避免与业务源码中的 /@/ 引用脱节。 */
export const projectAliases: AliasOptions = [
  { find: 'vue-i18n', replacement: 'vue-i18n/dist/vue-i18n.cjs.js' },
  { find: '/@', replacement: resolve(process.cwd(), '.', 'src') + '/' },
]
