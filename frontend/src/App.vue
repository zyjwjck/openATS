<script setup lang="ts">
/** 应用根组件：注入 UI 语言包并挂载路由出口。 */
import { appLocale } from './app-locale'
</script>

<template>
  <a-config-provider :locale="appLocale">
    <div class="ats-shell">
      <RouterView />
    </div>
  </a-config-provider>
</template>

<style lang="less">
html,
body {
  margin: 0;
  min-height: 100%;
}

#app {
  height: 100vh;
  font-family: 'Avenir', Helvetica, Arial, sans-serif;
}

.ats-shell {
  min-height: 100vh;
}
</style>