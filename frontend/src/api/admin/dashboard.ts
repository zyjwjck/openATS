import { createListRequest } from '/@/api/shared'

const SCOPE = '/ats/admin/dashboard'

const dashboardCountApi = createListRequest(`${SCOPE}/count`)
const dashboardSysInfoApi = createListRequest(`${SCOPE}/sysInfo`)

export { dashboardCountApi, dashboardSysInfoApi }
