import { createJsonCreateRequest, createSimpleGetRequest } from '/@/api/shared'

const BASE = '/ats/index/resumeSearch'

const searchResumeApi = createJsonCreateRequest(`${BASE}/search`)
const resumeSearchOptionsApi = createSimpleGetRequest(`${BASE}/options`)

export {
  searchResumeApi,
  resumeSearchOptionsApi
}
