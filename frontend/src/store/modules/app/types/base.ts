type FeatureFlag = boolean
type Dimension = number
type DisplayName = string

/** 应用界面的通用开关与维度配置。 */
export interface LayoutSettings {
  colorWeek: FeatureFlag
  navbar: FeatureFlag
  menu: FeatureFlag
  menuCollapse: FeatureFlag
  footer: FeatureFlag
  globalSettings: FeatureFlag
}

/** 主题与尺寸相关的展示配置。 */
export interface ThemeSettings {
  themeColor: DisplayName
  menuWidth: Dimension
  theme: DisplayName
}
