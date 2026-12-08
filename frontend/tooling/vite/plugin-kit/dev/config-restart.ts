/** 配置变更自动重启插件。 */
import ViteRestart from 'vite-plugin-restart'

const configPatterns = () => ['*.config.[jt]s', '**/config/*.[jt]s']

export const createConfigRestart = () =>
  ViteRestart({ restart: configPatterns() })