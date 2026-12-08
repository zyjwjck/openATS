<template>
  <nav class="quick-nav">
    <a
      v-for="entry in entries"
      :key="entry.label"
      :class="{ 'is-current': entry.isActive(currentRoute) }"
      @click="entry.navigate()"
    >{{ entry.label }}</a>
  </nav>
</template>

<script setup lang="ts">
defineProps<{
  entries: Array<{
    label: string
    isActive: (route: any) => boolean
    navigate: () => void
  }>
  currentRoute: any
}>()
</script>

<style scoped lang="less">
.quick-nav {
  display: flex;
  align-items: center;
  gap: 28px;
  margin-right: 8px;

  a {
    color: #4d4d4d;
    font-size: 15px;
    line-height: 32px;
    cursor: pointer;
    transition: color 0.2s;

    &:hover {
      color: #4684e2;
    }

    &.is-current {
      color: #4684e2;
      font-weight: 600;
    }
  }
}
</style>
