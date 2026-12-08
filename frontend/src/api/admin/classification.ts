import { createCreateRequest as makeCreate, createListRequest as makeList, createRemoveRequest as makeDelete, createUpdateRequest as makeUpdate } from '/@/api/shared'

const ADMIN_CLASSES = '/ats/admin/classification'

const classList = makeList(`${ADMIN_CLASSES}/list`)
const classCreate = makeCreate(`${ADMIN_CLASSES}/create`)
const classUpdate = makeUpdate(`${ADMIN_CLASSES}/update`)
const classDelete = makeDelete(`${ADMIN_CLASSES}/delete`)

export { classList as listApi, classCreate as createApi, classUpdate as updateApi, classDelete as deleteApi }