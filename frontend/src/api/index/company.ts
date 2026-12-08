import { createListRequest as listReq, createCreateRequest as createReq, createUpdateRequest as updateReq } from '/@/api/shared'

const BASE = '/ats/index/company'

const userCompanyList = listReq(`${BASE}/list_user_company_api`)
const publicList = listReq(`${BASE}/list`)
const companyDetail = listReq(`${BASE}/detail`)
const siteConfig = listReq(`${BASE}/official_url`)
const companyCreate = createReq(`${BASE}/create`)
const companyUpdate = updateReq(`${BASE}/update`)

export { userCompanyList as listUserCompanyApi, publicList as listPublicApi, companyDetail as detailApi, siteConfig as getSiteConfigApi, companyCreate as createApi, companyUpdate as updateApi }