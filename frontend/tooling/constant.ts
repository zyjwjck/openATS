/** 构建期常量：集中管理开发端口与构建开关 */
const buildSettings = {
  devPort: 5178,
  enableAnalysis: false,
  enableCompression: true,
} as const

export const VITE_PORT = buildSettings.devPort;
export const ANALYSIS = buildSettings.enableAnalysis;
export const COMPRESSION = buildSettings.enableCompression;
