/** 构建产物体积可视化插件：受 ANALYSIS 开关控制。 */
import visualizer from 'rollup-plugin-visualizer'
import { ANALYSIS } from '../../../constant'

const REPORT_TARGET = 'dist/report.html'
const OPEN_REPORT = false
const GZIP_SIZING = true
const INLINE_SOURCEMAP = false

function buildReportOptions() {
  return {
    filename: REPORT_TARGET,
    open: OPEN_REPORT,
    gzipSize: GZIP_SIZING,
    emitFile: INLINE_SOURCEMAP,
  }
}

export function createBundleReport() {
  return ANALYSIS ? visualizer(buildReportOptions()) : []
}