// HTTP 客户端：统一注入身份请求头并按业务码归一响应
import axios from 'axios'
import type {
  AxiosInstance,
  AxiosRequestConfig,
  AxiosResponse,
  InternalAxiosRequestConfig
} from 'axios'
import { ADMIN_USER_TOKEN, BASE_URL, USER_TOKEN } from '/@/store/constants'
import type { IResponse } from './type'

const apiClient: AxiosInstance = axios.create({
  baseURL: `${BASE_URL}`,
  timeout: 15000
})

function injectAuthHeaders(config: InternalAxiosRequestConfig) {
  config.headers.ADMINTOKEN = localStorage.getItem(ADMIN_USER_TOKEN)
  config.headers.TOKEN = localStorage.getItem(USER_TOKEN)
  // 让后端日志能识别请求发生在哪个前端页面（后端读 HTTP_PAGE）
  config.headers.PAGE = typeof window !== 'undefined' ? window.location.pathname : ''
  return config
}

function onRequestError(error: any) {
  return Promise.reject(error)
}

apiClient.interceptors.request.use(injectAuthHeaders, onRequestError)

function onResponse(response: AxiosResponse) {
  const httpOk = response.status === 200
  const bizOk = response.data.code === 0 || response.data.code === 200
  return httpOk && bizOk ? response : Promise.reject(response.data)
}

function onResponseError(error: any) {
  const code = error.response?.status
  if (code === 404 || code === 403) {
    // 预留：针对特定状态码的后续处理
  }
  return Promise.reject(error)
}

apiClient.interceptors.response.use(onResponse, onResponseError)

async function dispatchRequest<T = any>(config: AxiosRequestConfig): Promise<T> {
  const response = await apiClient.request<any, AxiosResponse<IResponse>>(config)
  return response.data as T
}

function httpGet<T = any>(config: AxiosRequestConfig): Promise<T> {
  return dispatchRequest({ ...config, method: 'GET' })
}

function httpPost<T = any>(config: AxiosRequestConfig): Promise<T> {
  return dispatchRequest({ ...config, method: 'POST' })
}

export { httpGet as get, httpPost as post }
export default dispatchRequest
export type { AxiosInstance, AxiosResponse }