<template>
  <div class="result-page">
    <SiteHeader />
    <main class="result-page__main">
      <JdListContent />
    </main>
    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
/**
 * 搜索结果页骨架：沿用门户的顶部与底部，中间换成岗位列表组件。
 * 查询参数与筛选逻辑由 JdListContent 自行处理。
 */
import SiteHeader from '/@/views/index/components/header.vue'
import SiteFooter from '/@/views/index/components/footer.vue'
import JdListContent from '/@/views/index/components/jd-list-content.vue'
</script>

<style scoped lang="less">
.result-page {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  background-color: #f5f7fa;

  &__main {
    flex: 1;
    width: 100%;
  }
}
</style>