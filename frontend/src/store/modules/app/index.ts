import { defineStore } from 'pinia'
import piniaStore from '/@/store/index'
import { createAppState } from './state'
import { updateSettings, toggleTheme } from './actions'

const useAppStore = defineStore('app', {
  state: createAppState,
  actions: { updateSettings, toggleTheme },
  persist: {
    key: 'app-theme',
    storage: localStorage,
    paths: ['theme']
  }
})

export { useAppStore }

export function useAppOutsideStore() {
  return useAppStore(piniaStore)
}