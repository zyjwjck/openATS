import type { ServerOptions } from 'vite'
import { VITE_PORT } from '../../constant'

/** 本地开发服务器参数集中在此，便于与主配置解耦。 */
export function createDevServer(): ServerOptions {
  return {
    hmr: { overlay: false },
    port: VITE_PORT,
    strictPort: true,
    open: false,
    cors: true,
    host: '0.0.0.0',
    https: false,
    watch: {
      ignored: ['**/dist/**', '**/node_modules/**', '**/.git/**'],
    },
  }
}
