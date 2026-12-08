<template>
  <div class="notice-list">
    <div class="notice-row" v-for="item in notices" :key="item.id || item.title">
      <div class="notice-info">
        <span class="notice-title">{{ item.title }}</span>
        <time class="notice-time">{{ item.create_time }}</time>
      </div>
      <p class="notice-text">{{ item.content }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{ notices: any[] }>()
</script>

<style scoped lang="less">
.notice-row {
  padding-top: 16px;
}

.notice-info {
  margin-bottom: 12px;
}

.notice-title {
  color: #315c9e;
  font-size: 14px;
  font-weight: 500;
}

.notice-time {
  margin-left: 16px;
  color: #a1adc5;
  font-size: 14px;
}

.notice-text {
  margin-top: 4px;
  color: #484848;
  font-size: 14px;
  line-height: 22px;
}
</style>
