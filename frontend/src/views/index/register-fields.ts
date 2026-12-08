import MailIcon from '/@/assets/images/mail-icon.svg'
import PwdIcon from '/@/assets/images/pwd-icon.svg'

export type RegisterFormKey = 'username' | 'password' | 'repassword'

/** 注册表单的书写字段与图标配置。 */
export const credentialFields: Array<{
  key: RegisterFormKey
  icon: string
  type: string
  placeholder: string
}> = [
  { key: 'username', icon: MailIcon, type: 'text', placeholder: '请输入邮箱' },
  { key: 'password', icon: PwdIcon, type: 'password', placeholder: '请输入密码' },
  { key: 'repassword', icon: PwdIcon, type: 'password', placeholder: '请再次输入密码' }
]

/** 注册身份选项：求职者 / 企业招聘方。 */
export const roleOptions = [
  { value: '0', label: '求职者' },
  { value: '1', label: '企业HR' }
]
