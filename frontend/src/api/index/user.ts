import { createFormCreateRequest as formPost, createJsonCreateRequest as jsonPost, createJsonUpdateRequest as jsonUpdate, createListRequest as listReq, createUpdateRequest as updateReq } from '/@/api/shared'

const USER_PATHS = {
  info: '/ats/index/user/info',
  login: '/ats/index/user/login',
  register: '/ats/index/user/register',
  changePwd: '/ats/index/user/updatePwd',
  edit: '/ats/index/user/update',
} as const

const userInfo = listReq(USER_PATHS.info)
const doLogin = formPost(USER_PATHS.login)
const doRegister = jsonPost(USER_PATHS.register)
const changePassword = jsonUpdate(USER_PATHS.changePwd)
const editProfile = updateReq(USER_PATHS.edit)

export { userInfo as detailApi, doLogin as userLoginApi, doRegister as userRegisterApi, changePassword as updateUserPwdApi, editProfile as updateUserInfoApi }