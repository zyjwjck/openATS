import { createJsonCreateRequest as jsonCreate, createListRequest as listReq, createCreateRequest as createReq, createRemoveRequest as removeReq, createUpdateRequest as updateReq, createFormCreateRequest as formCreate } from '/@/api/shared'

const COMPANY_ADMIN = '/ats/admin/company'

const companyList = listReq(`${COMPANY_ADMIN}/list`)
const companyCreate = createReq(`${COMPANY_ADMIN}/create`)
const companyUpdate = updateReq(`${COMPANY_ADMIN}/update`)
const companyDelete = removeReq(`${COMPANY_ADMIN}/delete`)
const siteConfig = listReq(`${COMPANY_ADMIN}/official_url`)
const saveConfig = jsonCreate(`${COMPANY_ADMIN}/official_url/save`)
const uploadLogo = formCreate(`${COMPANY_ADMIN}/logo/upload`)

export { companyList as listApi, companyCreate as createApi, companyUpdate as updateApi, companyDelete as deleteApi, siteConfig as getSiteConfigApi, saveConfig as saveSiteConfigApi, uploadLogo as uploadLogoApi }