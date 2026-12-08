import { createListRequest } from '/@/api/shared'

const PREFIX = '/ats/index/haibao'

const listApi = createListRequest(`${PREFIX}/list`)

export { listApi }
