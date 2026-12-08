import type { PluginOption } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueJsx from '@vitejs/plugin-vue-jsx'
import { createComponentRegistry } from './core/component-registry'
import { createAutoImportPlugin } from './core/auto-import'
import { createGzipPlugin } from './build/gzip'
import { createConfigRestart } from './dev/config-restart'
import { createProgressBar } from './dev/progress-bar'
import { createBundleReport } from './build/bundle-report'

/** 按固定顺序装配全部 Vite 插件。 */
export function buildPluginChain(): PluginOption[] {
  return [
    vue(),
    vueJsx(),
    createComponentRegistry(),
    createAutoImportPlugin(),
    createGzipPlugin(),
    createConfigRestart(),
    createProgressBar(),
    createBundleReport(),
  ]
}
