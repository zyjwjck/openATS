// 通用工具：时间格式化，按位数补零后拼接日期与时间片段
function zeroPad(value: number) {
  return value < 10 ? `0${value}` : `${value}`
}

export function formatDateTime(dateTime: number | string | null, includeSeconds = false) {
  if (dateTime === null || dateTime === undefined) {
    return ''
  }

  const dt = new Date(parseInt(String(dateTime), 10))
  const year = dt.getFullYear()
  const month = zeroPad(dt.getMonth() + 1)
  const day = zeroPad(dt.getDate())
  const datePart = `${year}-${month}-${day}`

  if (!includeSeconds) {
    return datePart
  }

  const hours = zeroPad(dt.getHours())
  const minutes = zeroPad(dt.getMinutes())
  const seconds = zeroPad(dt.getSeconds())
  return `${datePart} ${hours}:${minutes}:${seconds}`
}