import { createCrudRequestKit } from '/@/api/shared'

const ADMIN_NOTICE_ENDPOINTS = {
  list: '/ats/admin/system_notice/list',
  create: '/ats/admin/system_notice/create',
  update: '/ats/admin/system_notice/update',
  delete: '/ats/admin/system_notice/delete'
} as const

const noticeRequests = createCrudRequestKit(ADMIN_NOTICE_ENDPOINTS)

export const listApi = noticeRequests.list
export const createApi = noticeRequests.create
export const updateApi = noticeRequests.update
export const deleteApi = noticeRequests.remove
