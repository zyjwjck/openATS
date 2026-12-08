const CANDIDATE_SESSION = {
  id: 'user_id',
  name: 'user_name',
  token: 'user_token',
  role: 'user_jd_role',
} as const

const ADMIN_SESSION = {
  id: 'admin_user_id',
  name: 'admin_user_name',
  token: 'admin_user_token',
  avatar: 'admin_user_avatar',
} as const

const USER_ID = CANDIDATE_SESSION.id
const USER_NAME = CANDIDATE_SESSION.name
const USER_TOKEN = CANDIDATE_SESSION.token
const USER_JD_ROLE = CANDIDATE_SESSION.role

const ADMIN_USER_ID = ADMIN_SESSION.id
const ADMIN_USER_NAME = ADMIN_SESSION.name
const ADMIN_USER_TOKEN = ADMIN_SESSION.token
const ADMIN_USER_AVATAR = ADMIN_SESSION.avatar

export {
  USER_ID,
  USER_NAME,
  USER_TOKEN,
  USER_JD_ROLE,
  ADMIN_USER_ID,
  ADMIN_USER_NAME,
  ADMIN_USER_TOKEN,
  ADMIN_USER_AVATAR
}
