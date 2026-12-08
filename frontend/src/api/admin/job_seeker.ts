import { createCrudRequestKit } from '/@/api/shared'

const SEEKER_ENDPOINTS = {
  list: '/ats/admin/job_seeker/list',
  create: '/ats/admin/job_seeker/create',
  update: '/ats/admin/job_seeker/update',
  delete: '/ats/admin/job_seeker/delete'
} as const

const seekerRequests = createCrudRequestKit(SEEKER_ENDPOINTS)

export const listApi = seekerRequests.list
export const createApi = seekerRequests.create
export const updateApi = seekerRequests.update
export const deleteApi = seekerRequests.remove
