import { createListRequest as fetchLogs } from '/@/api/shared'

const ADMIN_LOGS = '/ats/admin'

const loginLogs = fetchLogs(`${ADMIN_LOGS}/loginLog/list`)
const opLogs = fetchLogs(`${ADMIN_LOGS}/opLog/list`)
const errorLogs = fetchLogs(`${ADMIN_LOGS}/errorLog/list`)

export { loginLogs as listLoginLogApi, opLogs as listOpLogListApi, errorLogs as listErrorLogListApi }