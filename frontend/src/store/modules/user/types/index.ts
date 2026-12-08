/** 聚合用户仓库类型，保持原有导出名不变。 */
import type { LoginSession, AdminSession } from './identity'

export type { RoleType } from './identity'
export type { LoginSession, AdminSession } from './identity'

/** 用户仓库状态：登录账号 + 后台管理员两组身份。 */
export interface UserState extends LoginSession, AdminSession {}