import { defineStore } from 'pinia'
import { createUserState } from './state'
import { userActions } from './actions'

export const useUserStore = defineStore('user', {
  state: createUserState,
  actions: userActions,
})