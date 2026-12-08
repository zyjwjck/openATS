import {
  ADMIN_USER_ID,
  ADMIN_USER_NAME,
  ADMIN_USER_TOKEN,
  USER_ID,
  USER_NAME,
  USER_TOKEN
} from '/@/store/constants'

/** 仓库字段与本地存储键的对应关系。 */
export const sessionFieldMap = {
  user_id: USER_ID,
  user_name: USER_NAME,
  user_token: USER_TOKEN,
  admin_user_id: ADMIN_USER_ID,
  admin_user_name: ADMIN_USER_NAME,
  admin_user_token: ADMIN_USER_TOKEN
}
