/** 构建期 gzip 压缩插件：大于阈值时生成 .gz 产物。 */
import viteCompression from 'vite-plugin-compression'
import { COMPRESSION } from '../../../constant'

const GZIP_OPTIONS = {
  algorithm: 'gzip',
  ext: '.gz',
  threshold: 10240,
  deleteOriginFile: false,
  disable: false,
  verbose: true,
}

export function createGzipPlugin() {
  return COMPRESSION ? viteCompression(GZIP_OPTIONS) : []
}