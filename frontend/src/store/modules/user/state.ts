import type { UserState } from './types'
import {
  USER_ID,
  USER_NAME,
  USER_TOKEN,
  USER_JD_ROLE
} from '/@/store/constants'

/** 用户仓库初始状态：身份信息优先从本地存储恢复。 */
export function createUserState(): UserState {
  return {
    user_id: localStorage.getItem(USER_ID) ? Number(localStorage.getItem(USER_ID)) : undefined,
    user_name: localStorage.getItem(USER_NAME) || undefined,
    user_token: localStorage.getItem(USER_TOKEN) || undefined,
    jd_role: localStorage.getItem(USER_JD_ROLE) || undefined,
    admin_user_id: undefined,
    admin_user_name: undefined,
    admin_user_token: undefined,
  }
}
