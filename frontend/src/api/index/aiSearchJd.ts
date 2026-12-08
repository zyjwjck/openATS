import { get as httpGet } from '/@/utils/http/axios'

const ROUTES = {
  trigger: '/ats/index/aiSearchJd/trigger',
  detail: '/ats/index/aiSearchJd/detail',
  eligibility: '/ats/index/aiSearchJd/eligibility',
} as const

const triggerSearch = () => httpGet<any>({ url: ROUTES.trigger, params: {}, data: {}, headers: {} })
const fetchDetail = () => httpGet<any>({ url: ROUTES.detail, params: {}, data: {}, headers: {} })
const checkEligibility = () => httpGet<any>({ url: ROUTES.eligibility, params: {}, data: {}, headers: {} })

export { triggerSearch as triggerAiSearchJdApi, fetchDetail as detailAiSearchJdApi, checkEligibility as eligibilityAiSearchJdApi }