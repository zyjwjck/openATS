/** 聚合应用仓库的类型定义，外部统一从本入口导入。 */
import type { LayoutSettings, ThemeSettings } from './base'

export type { LayoutSettings, ThemeSettings } from './base'

/** 应用仓库完整状态：分组配置 + 任意扩展字段。 */
export interface AppState extends LayoutSettings, ThemeSettings {
  [key: string]: unknown
}
