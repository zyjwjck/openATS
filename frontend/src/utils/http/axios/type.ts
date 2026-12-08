export interface ResponseConfig {
  unwrap?: boolean
}

// 接口返回体的字段约定
export interface IResponse<T = any> {
  status: string | number
  code: number | string
  message: string
  result: T
}

export interface UserCredentials {
  account: string
  secret: string
}