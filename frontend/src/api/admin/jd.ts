import {
  createListRequest,
  createCreateRequest,
  createUpdateRequest,
  createRemoveRequest,
  createSimpleGetRequest
} from '/@/api/shared'

const PREFIX = '/ats/admin/jd'

const listApi = createListRequest(`${PREFIX}/list`)
const createApi = createCreateRequest(`${PREFIX}/create`)
const updateApi = createUpdateRequest(`${PREFIX}/update`)
const updateStatusApi = createRemoveRequest(`${PREFIX}/update_status`)
const deleteApi = createRemoveRequest(`${PREFIX}/delete`)
const detailApi = createSimpleGetRequest('/api/jd/detail')
const hrListApi = createListRequest(`${PREFIX}/hrList`)

export { listApi, createApi, updateApi, updateStatusApi, deleteApi, detailApi, hrListApi }
