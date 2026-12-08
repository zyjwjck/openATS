/**
 * 站点 head 配置：后台更新后动态覆盖 index.html 中的静态默认值。
 * 未配置的字段回退到页面首次加载时的静态内容。
 */
import { BASE_URL } from '/@/store/constants'

interface SiteHeadConfig {
  site_title?: string
  site_description?: string
  site_keywords?: string
  theme_color?: string
  logo?: string
}

function readMeta(name: string): string {
  return document.head.querySelector(`meta[name="${name}"]`)?.getAttribute('content') || ''
}

export const siteHeadDefaults = {
  site_title: document.title,
  site_description: readMeta('description'),
  site_keywords: readMeta('keywords'),
  theme_color: readMeta('theme-color'),
}

const originalFavicon = document.head.querySelector('link[rel~="icon"]')?.getAttribute('href') || ''

function upsertMeta(name: string, content: string): void {
  let element = document.head.querySelector(`meta[name="${name}"]`)
  if (!element) {
    element = document.createElement('meta')
    element.setAttribute('name', name)
    document.head.appendChild(element)
  }
  element.setAttribute('content', content)
}

function assetUrl(value: string): string {
  if (/^(https?:|data:|blob:)/i.test(value)) return value
  return BASE_URL + (value.startsWith('/') ? value : '/upload/' + value)
}

function faviconType(href: string): string {
  const suffix = href.split('?')[0].split('.').pop()?.toLowerCase()
  if (suffix === 'png') return 'image/png'
  if (suffix === 'svg') return 'image/svg+xml'
  if (suffix === 'webp') return 'image/webp'
  if (suffix === 'jpg' || suffix === 'jpeg') return 'image/jpeg'
  return 'image/x-icon'
}

function setFavicon(href: string): void {
  const links = document.head.querySelectorAll('link[rel~="icon"]')
  if (!links.length) {
    const link = document.createElement('link')
    link.rel = 'icon'
    document.head.appendChild(link)
    link.href = href
    return
  }
  links.forEach((link) => {
    link.setAttribute('href', href)
    link.setAttribute('type', faviconType(href))
  })
}

export function applySiteHead(config: SiteHeadConfig): void {
  document.title = config.site_title || siteHeadDefaults.site_title
  upsertMeta('description', config.site_description || siteHeadDefaults.site_description)
  upsertMeta('keywords', config.site_keywords || siteHeadDefaults.site_keywords)
  upsertMeta('theme-color', config.theme_color || siteHeadDefaults.theme_color)
  setFavicon(config.logo ? assetUrl(config.logo) : originalFavicon)
}
