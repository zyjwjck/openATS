import {
  createListRequest,
  createFormCreateRequest,
  createUpdateRequest,
  createRemoveRequest,
  createSimpleGetRequest,
  createFormRemoveRequest
} from '/@/api/shared'

const BASE = '/ats/index/jd'

const listApi = createListRequest(`${BASE}/list`)
const listUserJdApi = createListRequest(`${BASE}/list_user_jd`)
const createApi = createFormCreateRequest(`${BASE}/create`)
const updateApi = createUpdateRequest(`${BASE}/update`)
const updateStatusApi = createRemoveRequest(`${BASE}/update_status`)
const deleteApi = createFormRemoveRequest(`${BASE}/delete`)
const detailApi = createSimpleGetRequest(`${BASE}/detail`)
const similarJdApi = createSimpleGetRequest(`${BASE}/similar`)
const blockJdApi = createRemoveRequest(`${BASE}/blockJd`)
const unblockJdApi = createRemoveRequest(`${BASE}/unblockJd`)
const getBlockedJdListApi = createSimpleGetRequest(`${BASE}/getBlockedJdList`)
const addFavoriteUserApi = createRemoveRequest(`${BASE}/addFavoriteUser`)
const getFavoriteJdListApi = createSimpleGetRequest(`${BASE}/getFavoriteJdList`)
const removeFavoriteUserApi = createRemoveRequest(`${BASE}/removeFavoriteUser`)

export {
  listApi,
  listUserJdApi,
  createApi,
  updateApi,
  updateStatusApi,
  deleteApi,
  detailApi,
  similarJdApi,
  blockJdApi,
  unblockJdApi,
  getBlockedJdListApi,
  addFavoriteUserApi,
  getFavoriteJdListApi,
  removeFavoriteUserApi
}
