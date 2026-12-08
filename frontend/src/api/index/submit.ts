import { get as httpGet, post as httpPost } from '/@/utils/http/axios'

const SUBMIT_ROUTES = {
  userSubmissions: '/ats/index/submit/list_user_submit_api',
  receivedResumes: '/ats/index/submit/list_received_resume_api',
  favorite: '/ats/index/submit/toggle_favorite',
  submit: '/ats/index/submit/create',
  status: '/ats/index/submit/update_status',
  batchStatus: '/ats/index/submit/batch_update_status',
} as const

const fetchUserSubmissions = (params: any) => httpGet<any>({ url: SUBMIT_ROUTES.userSubmissions, params, data: {}, headers: {} })
const fetchReceivedResumes = (params: any) => httpGet<any>({ url: SUBMIT_ROUTES.receivedResumes, params, data: {}, headers: {} })
const toggleFavorite = (params: any) => httpPost<any>({ url: SUBMIT_ROUTES.favorite, params: {}, data: params, headers: {} })
const createSubmission = (data: any) => httpPost<any>({ url: SUBMIT_ROUTES.submit, params: {}, data, headers: { 'Content-Type': 'multipart/form-data;charset=utf-8' } })
const changeStatus = (params: any) => httpPost<any>({ url: SUBMIT_ROUTES.status, params, data: {}, headers: {} })
const batchChangeStatus = (data: any) => httpPost<any>({ url: SUBMIT_ROUTES.batchStatus, params: {}, data, headers: {} })

export { fetchUserSubmissions as listUserSubmitApi, fetchReceivedResumes as listReceivedResumeApi, toggleFavorite as toggleFavoriteApi, createSubmission as createSubmitApi, changeStatus as updateStatusApi, batchChangeStatus as batchUpdateStatusApi }