import { createCrudRequestKit } from '/@/api/shared'

const MODEL_CONFIG_ENDPOINTS = {
  list: '/ats/admin/model_config/list',
  create: '/ats/admin/model_config/create',
  update: '/ats/admin/model_config/update',
  delete: '/ats/admin/model_config/delete'
} as const

const modelRequests = createCrudRequestKit(MODEL_CONFIG_ENDPOINTS)

export const listApi = modelRequests.list
export const createApi = modelRequests.create
export const updateApi = modelRequests.update
export const deleteApi = modelRequests.remove
