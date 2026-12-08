// 统一响应包装与分页切片工具
import type { Recoverable } from 'repl'

const SUCCESS_CODE = 200
const EMPTY_CODE = -1
const OK_TEXT = 'ok'
const FAIL_TEXT = 'fail'
const DEFAULT_SUCCESS_MSG = 'Request success'
const DEFAULT_FAIL_MSG = 'Request failed'

interface PageInfo {
  page: number
  pageSize: number
}

interface ApiPayload<T> {
  code: number
  result: T
  message: string
  status: string
}

function wrapResponse<T>(code: number, result: T, message: string, status: string): ApiPayload<T> {
  return { code, result, message, status }
}

function offsetOf({ page, pageSize }: PageInfo): number {
  return (page - 1) * Number(pageSize)
}

function takeSublist<T>(items: T[], start: number, size: number): T[] {
  const stop = Math.min(start + size, items.length)
  return items.slice(start, stop)
}

export function okResult<T = Recoverable>(result: T, opts: { message?: string } = {}) {
  return wrapResponse(SUCCESS_CODE, result, opts.message ?? DEFAULT_SUCCESS_MSG, OK_TEXT)
}

export function failResult(message = DEFAULT_FAIL_MSG, opts: { code?: number; result?: any } = {}) {
  return wrapResponse(opts.code ?? EMPTY_CODE, opts.result ?? null, message, FAIL_TEXT)
}

export function pageOkResult<T = any>(
  page: number,
  pageSize: number,
  list: T[],
  opts: { message?: string } = {}
) {
  const from = offsetOf({ page, pageSize })
  const items = takeSublist(list, from, Number(pageSize))
  return {
    ...wrapResponse(SUCCESS_CODE, { items, total: list.length }, DEFAULT_SUCCESS_MSG, OK_TEXT),
    message: opts.message ?? OK_TEXT,
  }
}

export function paginate<T = any>(pageNo: number, pageSize: number, array: T[]): T[] {
  return takeSublist(array, offsetOf({ page: pageNo, pageSize }), Number(pageSize))
}

export interface requestParams {
  method: string
  body: any
  headers?: { authorization?: string }
  query: any
}

export function extractToken({ headers }: requestParams): string | undefined {
  return headers?.authorization
}