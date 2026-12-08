import { createCreateRequest as addReq, createFormRemoveRequest as removeReq, createListRequest as fetchReq } from '/@/api/shared'

const COLLECT_PATHS = {
  fetch: '/api/jdCollect/getUserCollectList',
  add: '/api/jdCollect/collect',
  remove: '/api/jdCollect/unCollect'
} as const

const addCollect = addReq(COLLECT_PATHS.add)
const removeCollect = removeReq(COLLECT_PATHS.remove)
const fetchCollects = fetchReq(COLLECT_PATHS.fetch)

export { addCollect as collectApi, removeCollect as unCollectApi, fetchCollects as userCollectListApi }