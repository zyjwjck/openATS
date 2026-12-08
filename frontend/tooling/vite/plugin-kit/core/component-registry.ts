/**
 * 组件自动注册插件：扫描项目组件并按 Ant Design Vue 解析器按需加载。
 */
import Components from 'unplugin-vue-components/vite'
import { VueUseComponentsResolver, AntDesignVueResolver } from 'unplugin-vue-components/resolvers'

const SCAN_DIRECTORIES = ['src/components']
const FILE_EXTENSIONS = ['vue']
const GENERATED_DECLARATION = 'types/generated/components.d.ts'

const SOURCE_GLOBS = [/\.vue$/, /\.vue\?vue/]
const EXCLUDED_PATHS = [/[\\/]node_modules[\\/]/, /[\\/]\.git[\\/]/, /[\\/]\.nuxt[\\/]/]

function registryOptions() {
  return {
    dirs: SCAN_DIRECTORIES,
    extensions: FILE_EXTENSIONS,
    deep: true,
    dts: GENERATED_DECLARATION,
    directoryAsNamespace: false,
    globalNamespaces: [],
    directives: true,
    importPathTransform: (value: string) => value,
    allowOverrides: false,
    include: SOURCE_GLOBS,
    exclude: EXCLUDED_PATHS,
    resolvers: [VueUseComponentsResolver(), AntDesignVueResolver()],
  }
}

export function createComponentRegistry() {
  return Components(registryOptions())
}