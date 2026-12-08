<template>
  <div class="page-card-shell">
    <div class="page-card-body">
      <slot />
    </div>
  </div>
</template>

<style scoped lang="less">
.page-card-shell {
  min-width: 0;
  background: #f5f7fa;
  border-radius: 10px;
  padding: 20px;
  box-sizing: border-box;
}

.page-card-body {
  min-height: 420px;
  background: #fff;
  border-radius: 10px;
  padding: 24px;
  box-sizing: border-box;
  box-shadow: 0 2px 12px rgba(20, 40, 80, 0.05);
}
</style>
