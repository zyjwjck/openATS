import { createCreateRequest as makeCreate, createFormCreateRequest as formPost, createJsonUpdateRequest as jsonUpdate, createListRequest as makeList, createRemoveRequest as makeRemove, createUpdateRequest as makeUpdate } from '/@/api/shared'

const ADMIN_PATHS = {
  login: '/ats/admin/adminLogin',
  list: '/ats/admin/usermanage/list',
  detail: '/api/user/detail',
  create: '/ats/admin/usermanage/create',
  update: '/ats/admin/usermanage/update',
  delete: '/ats/admin/usermanage/delete',
  resetPwd: '/ats/admin/usermanage/resetPwd'
} as const

const PORTAL_PATHS = {
  login: '/api/user/userLogin',
  register: '/api/user/userRegister',
  updatePwd: '/api/user/updatePwd',
  updateInfo: '/api/user/updateUserInfo'
} as const

export interface LoginData {
  username: string
  password: string
}

export const adminLogin = formPost(ADMIN_PATHS.login)
export const adminList = makeList(ADMIN_PATHS.list)
export const adminDetail = makeList(ADMIN_PATHS.detail)
export const adminCreate = makeCreate(ADMIN_PATHS.create)
export const adminUpdate = makeUpdate(ADMIN_PATHS.update)
export const adminDelete = makeRemove(ADMIN_PATHS.delete)
export const portalLogin = formPost(PORTAL_PATHS.login)
export const portalRegister = makeCreate(PORTAL_PATHS.register)
export const portalChangePwd = makeRemove(PORTAL_PATHS.updatePwd)
export const adminResetPwd = jsonUpdate(ADMIN_PATHS.resetPwd)
export const portalEditInfo = formPost(PORTAL_PATHS.updateInfo)

export {
  adminLogin as loginApi,
  adminList as listApi,
  adminDetail as detailApi,
  adminCreate as createApi,
  adminUpdate as updateApi,
  adminDelete as deleteApi,
  portalLogin as userLoginApi,
  portalRegister as userRegisterApi,
  portalChangePwd as updateUserPwdApi,
  adminResetPwd as resetPwdApi,
  portalEditInfo as updateUserInfoApi
}