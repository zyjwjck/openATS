/// <reference types="vite/client" />

type ComponentProps = Record<string, unknown>
type ComponentEmits = Record<string, unknown>

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const vueSfc: DefineComponent<ComponentProps, ComponentEmits, unknown>
  export default vueSfc
}

declare module 'virtual:*' {
  const virtualModule: unknown
  export default virtualModule
}