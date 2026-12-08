/** 账号角色标记：空、通配、管理员或普通用户。 */
type RoleValue = '' | '*' | 'admin' | 'user'

export type RoleType = RoleValue

interface SessionIdentityFields {
  user_id: any
  user_name: any
  user_token: any
  jd_role: any
}

/** 登录账号的身份与令牌信息。 */
export interface LoginSession extends SessionIdentityFields {}

interface AdminIdentityFields {
  admin_user_id: any
  admin_user_name: any
  admin_user_token: any
}

/** 后台管理员的身份与令牌信息。 */
export interface AdminSession extends AdminIdentityFields {}