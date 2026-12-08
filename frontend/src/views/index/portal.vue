<template>
  <div class="portal-layout">
    <SiteHeader />
    <main class="portal-layout__body">
      <SiteContent />
    </main>
    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
/**
 * 门户首页骨架：顶部导航 + 内容区 + 页脚。
 * 具体业务内容由 SiteContent 承载，本组件只负责三段式排布与背景。
 */
import SiteHeader from '/@/views/index/components/header.vue'
import SiteFooter from '/@/views/index/components/footer.vue'
import SiteContent from '/@/views/index/components/content.vue'
</script>

<style scoped lang="less">
.portal-layout {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  background-color: #f5f7fa;

  &__body {
    flex: 1;
    width: 100%;
  }
}
</style>
