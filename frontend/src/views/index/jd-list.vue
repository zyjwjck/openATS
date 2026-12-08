<template>
  <div class="portal-shell">
    <SiteHeader />
    <JdListContent :show-ad="true" />
    <SiteFooter />
  </div>
</template>

<script setup>
import SiteHeader from '/@/views/index/components/header.vue'
import SiteFooter from '/@/views/index/components/footer.vue'
import JdListContent from '/@/views/index/components/jd-list-content.vue'
</script>

<style scoped lang="less">
.portal-shell {
  min-height: 100vh;
  background: #f5f7fa;
}
</style>