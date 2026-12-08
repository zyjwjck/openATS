/**
 * 依赖自动导入插件：vue / pinia / vue-router 等常用 API 免手写 import。
 */
import AutoImport from 'unplugin-auto-import/vite'

const IMPORT_PRESETS = ['vue', 'pinia', 'vue-router']
const COMPOSABLE_SOURCES = [{ '@vueuse/core': [] }]
const NAIVE_DIALOG_APIS = ['useDialog', 'useMessage', 'useNotification', 'useLoadingBar']

const GENERATED_TYPES = 'types/generated/auto-imports.d.ts'

export function createAutoImportPlugin() {
  return AutoImport({
    dts: GENERATED_TYPES,
    imports: [...IMPORT_PRESETS, ...COMPOSABLE_SOURCES, { 'naive-ui': NAIVE_DIALOG_APIS }],
    resolvers: [],
  })
}