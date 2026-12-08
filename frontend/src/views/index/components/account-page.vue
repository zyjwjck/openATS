<template>
  <div class="account-page">
    <Header />
    <main class="account-page-body">
      <RouterView />
    </main>
    <Footer />
  </div>
</template>

<script setup lang="ts">
import Header from './header.vue'
import Footer from './footer.vue'
</script>

<style scoped lang="less">
.account-page {
  display: block;
  min-height: 100vh;
  background: #f5f7fa;
}

.account-page-body {
  width: 100%;
  max-width: 1280px;
  min-width: 800px;
  box-sizing: border-box;
  margin: 80px auto 24px;
  padding: 0 48px;
}
</style>
