import type { AppState } from './types'

/** 应用仓库的初始状态工厂。 */
export function createAppState(): AppState {
  return {
    title: 'FastVue3, 一个快速开箱即用的Vue3+Vite模板',
    h1: 'Vue3 + Vite3.x + TypeScript + Pinia大厂开发必备',
    theme: ''
  }
}
