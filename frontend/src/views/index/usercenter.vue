<template>
  <div class="hr-center-page">
    <SiteHeader />
    <div class="hr-center-main">
      <div class="hr-card-frame">
        <div class="hr-card-inner">
          <div class="hr-sidebar">
            <MineInfosView />
          </div>
          <div class="hr-content">
            <router-view />
          </div>
        </div>
      </div>
    </div>
    <SiteFooter />
  </div>
</template>
<script setup>
import SiteHeader from '/@/views/index/components/header.vue'
import SiteFooter from '/@/views/index/components/footer.vue'
import MineInfosView from '/@/views/index/user/mine-infos-view.vue'
</script>
<style scoped lang="less">
.hr-center-page {
  display: block;
  background: #f5f7fa;
  min-height: 100vh;
}

.hr-center-main {
  width: 100%;
  max-width: 1280px;
  min-width: 800px;
  box-sizing: border-box;
  margin: 80px auto 24px;
  padding: 0 48px;
}

.hr-card-frame {
  background: #f5f7fa;
  border-radius: 10px;
  padding: 20px;
  box-sizing: border-box;
}

.hr-card-inner {
  display: flex;
  align-items: stretch;
  min-height: 560px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(20, 40, 80, 0.05);
  overflow: hidden;
}

.hr-sidebar {
  flex: none;
  width: 235px;
  box-sizing: border-box;
  padding: 20px 0;
  background: #fff;
  border-right: 1px solid #eef0f3;
}

.hr-content {
  flex: 1;
  min-width: 0;
  padding: 24px;
  box-sizing: border-box;
}

.hr-card-inner :deep(.profile-sidebar) {
  width: 100%;
  margin-right: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
}

.hr-card-inner :deep(.content-list) {
  background: transparent;
  padding: 0;
  border-radius: 0;
  box-shadow: none;
  min-height: 0;
}
</style>