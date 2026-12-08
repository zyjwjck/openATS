import { createCreateRequest, createListRequest, createRemoveRequest, createUpdateRequest } from '/@/api/shared'

const PREFIX = '/ats/admin/haibao'

const listApi = createListRequest(`${PREFIX}/list`)
const createApi = createCreateRequest(`${PREFIX}/create`)
const updateApi = createUpdateRequest(`${PREFIX}/update`)
const deleteApi = createRemoveRequest(`${PREFIX}/delete`)

export { listApi, createApi, updateApi, deleteApi }
