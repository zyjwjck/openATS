import { loginApi as requestAdminLogin } from '/@/api/admin/usermanage'
import { userLoginApi } from '/@/api/index/user'
import {
  USER_ID, USER_NAME, USER_TOKEN, USER_JD_ROLE,
  ADMIN_USER_ID, ADMIN_USER_NAME, ADMIN_USER_TOKEN, ADMIN_USER_AVATAR
} from '/@/store/constants'

interface SessionField {
  storageKey: string
  dataKey: string
  fallback?: string
}

function persistSession(data: any, fields: SessionField[]) {
  fields.forEach(({ storageKey, dataKey, fallback = '' }) => {
    localStorage.setItem(storageKey, String(data?.[dataKey] ?? fallback))
  })
}

function clearSession(store: any, storageKeys: string[], stateFields: string[]) {
  storageKeys.forEach((key) => localStorage.removeItem(key))
  store.$patch((state: any) => {
    stateFields.forEach((field) => { state[field] = undefined })
  })
}

const USER_SESSION_FIELDS: SessionField[] = [
  { storageKey: USER_ID, dataKey: 'id' },
  { storageKey: USER_NAME, dataKey: 'username' },
  { storageKey: USER_TOKEN, dataKey: 'token' },
  { storageKey: USER_JD_ROLE, dataKey: 'jd_role' },
]

const ADMIN_SESSION_FIELDS: SessionField[] = [
  { storageKey: ADMIN_USER_ID, dataKey: 'id' },
  { storageKey: ADMIN_USER_NAME, dataKey: 'username' },
  { storageKey: ADMIN_USER_TOKEN, dataKey: 'admin_token' },
  { storageKey: ADMIN_USER_AVATAR, dataKey: 'avatar' },
]

/** 用户仓库的全部动作：登录态与管理员登录态的进出。 */
export const userActions = {
  async login(this: any, loginForm: any) {
    const response = await userLoginApi(loginForm)
    if (response.code === 0) {
      this.$patch((state: any) => {
        state.user_id = response.data.id
        state.user_name = response.data.username
        state.user_token = response.data.token
        state.jd_role = response.data.jd_role
      })
      persistSession(response.data, USER_SESSION_FIELDS)
    }
    return response
  },

  async logout(this: any) {
    clearSession(this, USER_SESSION_FIELDS.map((field) => field.storageKey), [
      'user_token', 'user_name', 'user_id', 'jd_role',
    ])
  },

  async adminLogin(this: any, loginForm: any) {
    const response = await requestAdminLogin(loginForm)
    if (response.code === 0) {
      this.$patch((state: any) => {
        state.admin_user_id = response.data.id
        state.admin_user_name = response.data.username
        state.admin_user_token = response.data.admin_token
      })
      persistSession(response.data, ADMIN_SESSION_FIELDS)
    }
    return response
  },

  async adminLogout(this: any) {
    clearSession(this, ADMIN_SESSION_FIELDS.map((field) => field.storageKey), [
      'admin_user_token', 'admin_user_name', 'admin_user_id',
    ])
  }
}
