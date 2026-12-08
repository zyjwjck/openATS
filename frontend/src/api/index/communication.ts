import { createFormCreateRequest, createListRequest } from '/@/api/shared'

const MESSAGE_ENDPOINTS = {
  all: '/ats/index/communication/list',
  byCompany: '/ats/index/communication/listByCompany',
  byUser: '/ats/index/communication/listByUser',
  send: '/ats/index/communication/create'
} as const

export const listApi = createListRequest(MESSAGE_ENDPOINTS.all)
export const listByCompanyApi = createListRequest(MESSAGE_ENDPOINTS.byCompany)
export const listByUserApi = createListRequest(MESSAGE_ENDPOINTS.byUser)
export const createApi = createFormCreateRequest(MESSAGE_ENDPOINTS.send)
