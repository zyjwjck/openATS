import { createListRequest } from '/@/api/shared'

const NOTICE_LIST_ENDPOINT = '/ats/index/system_notice/list_api'

export const listApi = createListRequest(NOTICE_LIST_ENDPOINT)
