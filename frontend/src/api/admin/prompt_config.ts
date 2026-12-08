import { createCrudRequestKit, createListRequest } from '/@/api/shared'

const PROMPT_ENDPOINTS = {
  list: '/ats/admin/prompt_config/list',
  detail: '/ats/admin/prompt_config/detail',
  create: '/ats/admin/prompt_config/create',
  update: '/ats/admin/prompt_config/update',
  delete: '/ats/admin/prompt_config/delete'
} as const

const promptRequests = createCrudRequestKit(PROMPT_ENDPOINTS)

export const listApi = promptRequests.list
export const detailApi = createListRequest(PROMPT_ENDPOINTS.detail)
export const createApi = promptRequests.create
export const updateApi = promptRequests.update
export const deleteApi = promptRequests.remove
