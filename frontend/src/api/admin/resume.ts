import { createCreateRequest as newReq, createListRequest as listReq, createRemoveRequest as delReq, createUpdateRequest as editReq } from '/@/api/shared'

const ADMIN_RESUME = '/ats/admin/resume'

const adminList = listReq(`${ADMIN_RESUME}/list`)
const adminCreate = newReq(`${ADMIN_RESUME}/create`)
const adminUpdate = editReq(`${ADMIN_RESUME}/update`)
const adminDelete = delReq(`${ADMIN_RESUME}/delete`)

export { adminList as listApi, adminCreate as createApi, adminUpdate as updateApi, adminDelete as deleteApi }