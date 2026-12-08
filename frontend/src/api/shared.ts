import { get, post } from '/@/utils/http/axios'

const MULTIPART = 'multipart/form-data;charset=utf-8'

export type QueryParams = Record<string, any>
export type BodyData = Record<string, any>

export function buildListRequest(path: string) {
  return (params?: QueryParams) => get<any>({ url: path, params: params ?? {}, data: {}, headers: {} })
}

export function buildCreateRequest(path: string) {
  return (data?: BodyData) =>
    post<any>({ url: path, params: {}, data: data ?? {}, headers: { 'Content-Type': MULTIPART } })
}

export function buildUpdateRequest(path: string) {
  return (params: QueryParams | undefined, data?: BodyData) =>
    post<any>({
      url: path,
      params: params ?? {},
      data: data ?? {},
      headers: { 'Content-Type': MULTIPART }
    })
}

export function buildRemoveRequest(path: string) {
  return (params?: QueryParams) => post<any>({ url: path, params: params ?? {}, headers: {} })
}

export function buildSimpleGetRequest(path: string) {
  return (params?: QueryParams) => get<any>({ url: path, params: params ?? {}, headers: {} })
}

export function buildJsonCreateRequest(path: string) {
  return (data?: BodyData) => post<any>({ url: path, params: {}, data: data ?? {}, headers: {} })
}

export function buildJsonUpdateRequest(path: string) {
  return (params: QueryParams | undefined, data?: BodyData) =>
    post<any>({ url: path, params: params ?? {}, data: data ?? {}, headers: {} })
}

export function buildFormCreateRequest(path: string) {
  return (data?: BodyData) =>
    post<any>({ url: path, data: data ?? {}, headers: { 'Content-Type': MULTIPART } })
}

export function buildFormRemoveRequest(path: string) {
  return (params?: QueryParams) =>
    post<any>({ url: path, params: params ?? {}, data: {}, headers: { 'Content-Type': MULTIPART } })
}

export interface CrudEndpoints {
  list: string
  create: string
  update: string
  delete: string
}

export interface CrudRequestKit {
  list: ReturnType<typeof buildListRequest>
  create: ReturnType<typeof buildCreateRequest>
  update: ReturnType<typeof buildUpdateRequest>
  remove: ReturnType<typeof buildRemoveRequest>
}

export function buildCrudRequestKit(endpoints: CrudEndpoints): CrudRequestKit {
  return {
    list: buildListRequest(endpoints.list),
    create: buildCreateRequest(endpoints.create),
    update: buildUpdateRequest(endpoints.update),
    remove: buildRemoveRequest(endpoints.delete)
  }
}

export { buildListRequest as createListRequest, buildCreateRequest as createCreateRequest, buildUpdateRequest as createUpdateRequest, buildRemoveRequest as createRemoveRequest, buildSimpleGetRequest as createSimpleGetRequest, buildJsonCreateRequest as createJsonCreateRequest, buildJsonUpdateRequest as createJsonUpdateRequest, buildFormCreateRequest as createFormCreateRequest, buildFormRemoveRequest as createFormRemoveRequest, buildCrudRequestKit as createCrudRequestKit }