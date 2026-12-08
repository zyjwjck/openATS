import { createCrudRequestKit } from '/@/api/shared'

const CHAT_TEMPLATE_ENDPOINTS = {
  list: '/ats/index/chatTemplate/list',
  create: '/ats/index/chatTemplate/create',
  update: '/ats/index/chatTemplate/update',
  delete: '/ats/index/chatTemplate/delete',
} as const

const chatTemplateKit = createCrudRequestKit(CHAT_TEMPLATE_ENDPOINTS)

const listApi = chatTemplateKit.list
const createApi = chatTemplateKit.create
const updateApi = chatTemplateKit.update
const removeApi = chatTemplateKit.remove

export { listApi, createApi, updateApi, removeApi }
