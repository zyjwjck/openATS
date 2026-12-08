<template>
  <div class="page-header">
    <div class="page-header-title">
      {{ title }}
      <span v-if="subtitle" class="page-header-subtitle">{{ subtitle }}</span>
    </div>
    <div class="page-header-actions"><slot /></div>
  </div>
</template>

<script setup lang="ts">
defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' }
})
</script>

<style scoped lang="less">
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin: 0 0 20px;
}

.page-header-title {
  color: #152844;
  font-weight: 600;
  font-size: 18px;
  line-height: 26px;
  padding-left: 12px;
  border-left: 3px solid #4684e2;
}

.page-header-subtitle {
  margin-left: 12px;
  color: #8c8c8c;
  font-size: 13px;
  font-weight: 400;
}

.page-header-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
</style>
