import { get as httpGet, post as httpPost } from '/@/utils/http/axios'

const BLOCK_PATHS = {
  fetch: '/ats/index/jd/getBlockedJdList',
  add: '/ats/index/jd/blockJd',
  remove: '/ats/index/jd/unblockJd'
} as const

const blockJd = (data: any) => httpPost<any>({ url: BLOCK_PATHS.add, params: {}, data, headers: {} })
const unblockJd = (params: any) => httpPost<any>({ url: BLOCK_PATHS.remove, params, headers: {} })
const fetchBlocked = (params: any) => httpGet<any>({ url: BLOCK_PATHS.fetch, params })

export { blockJd as blockApi, unblockJd as unblockApi, fetchBlocked as blockedListApi }