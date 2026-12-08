import { createCreateRequest as postCreate, createListRequest as fetchList, createRemoveRequest as deleteReq, createUpdateRequest as postUpdate } from '/@/api/shared'

const ROUTES = {
  detail: '/ats/index/resume/detail',
  create: '/ats/index/resume/create',
  update: '/ats/index/resume/update',
  label: '/ats/index/resume/update_label',
  quality: '/ats/index/resume/quality_result',
  reevaluate: '/ats/index/resume/reevaluate'
} as const

const resumeDetail = fetchList(ROUTES.detail)
const resumeCreate = postCreate(ROUTES.create)
const resumeUpdate = postUpdate(ROUTES.update)
const resumeLabel = deleteReq(ROUTES.label)
const resumeQuality = fetchList(ROUTES.quality)
const resumeReevaluate = deleteReq(ROUTES.reevaluate)

export { resumeDetail as detailApi, resumeCreate as createApi, resumeUpdate as updateApi, resumeLabel as updateLabelApi, resumeQuality as qualityResultApi, resumeReevaluate as reevaluateApi }