// Vite 主配置：只负责装配别名、插件与开发服务器参数
import { defineConfig, type UserConfig } from 'vite';
import { buildPluginChain } from './tooling/vite/plugin-kit';
import { projectAliases } from './tooling/vite/config/aliases';
import { createDevServer } from './tooling/vite/config/dev-server';

export default defineConfig((): UserConfig => ({
  base: '/',
  publicDir: 'public',
  resolve: { alias: projectAliases },
  plugins: buildPluginChain(),
  css: {},
  server: createDevServer(),
}));
