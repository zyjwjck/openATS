<template>
  <div class="jd-brief" :class="`is-${variant}`" @click="$emit('detail', jd)">
    <div class="jd-brief-title-row">
      <span class="jd-brief-name">{{ jd.title }}</span>
      <span class="jd-brief-salary">{{ jd.salary || salaryFallback }}</span>
    </div>
    <div class="jd-brief-meta">
      <span v-if="jd.location">{{ jd.location }}</span>
      <span v-if="jd.work_expe">{{ jd.work_expe }}</span>
      <span v-if="jd.education">{{ jd.education }}</span>
      <slot name="tags" :jd="jd" />
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  jd: Record<string, any>
  variant?: 'compact' | 'list'
  salaryFallback?: string
}>(), {
  variant: 'list',
  salaryFallback: '',
})

defineEmits<{ detail: [Record<string, any>] }>()
</script>

<style scoped lang="less">
.jd-brief {
  min-width: 0;
  cursor: pointer;

  &.is-compact {
    padding: 16px 20px;
    box-sizing: border-box;

    .jd-brief-title-row {
      margin-bottom: 12px;
    }

    .jd-brief-name {
      max-width: 200px;
      margin-right: 8px;
      color: #222;
      font-size: 16px;
    }

    .jd-brief-salary {
      font-size: 16px;
    }

    .jd-brief-meta {
      height: 22px;
      overflow: hidden;

      span {
        height: 18px;
        padding-right: 20px;
        background: #f8f8f8;
      }
    }
  }

  &.is-list {
    flex: 1;

    .jd-brief-title-row {
      margin-bottom: 8px;
    }

    .jd-brief-name {
      color: #152844;
      font-size: 17px;
      font-weight: 600;

      &:hover {
        color: #4684e2;
      }
    }

    .jd-brief-salary {
      font-size: 16px;
      font-weight: 600;
    }

    .jd-brief-meta {
      gap: 8px 16px;

      :deep(.cls) {
        color: #4684e2;
        background: #eef4ff;
        padding: 1px 8px;
        border-radius: 4px;
      }
    }
  }
}

.jd-brief-title-row {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.jd-brief-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 500;
  line-height: 22px;
}

.jd-brief-salary {
  flex: none;
  color: #fe574a;
  line-height: 22px;
}

.jd-brief-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 400;
  color: #666;

  span {
    display: inline-block;
    line-height: 18px;
    border-radius: 4px;
  }
}
</style>
