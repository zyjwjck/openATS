<template>
  <div class="item flex-view logo-item">
    <div class="label">{{ label }}</div>
    <div class="right-box logo-box flex-view">
      <div class="logo-frame">
        <img v-if="previewUrl" :src="previewUrl" class="logo" :alt="label">
        <img v-else :src="defaultImage" class="logo" :alt="`默认${label}`">
      </div>
      <div class="logo-actions">
        <a-upload
          name="file"
          accept="image/*"
          :multiple="false"
          :show-upload-list="false"
          :before-upload="handleBeforeUpload"
        >
          <a-button size="small" type="primary">{{ actionLabel }}</a-button>
        </a-upload>
        <p class="tip">{{ tip }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  label?: string
  actionLabel?: string
  previewUrl?: string
  defaultImage: string
  tip?: string
}>(), {
  label: '公司 Logo',
  actionLabel: '更换 Logo',
  previewUrl: '',
  tip: '支持 GIF / PNG / JPEG，小于 4 MB，建议使用正方形图片',
})

const emit = defineEmits<{ file: [File] }>()

function handleBeforeUpload(file: File) {
  emit('file', file)
  return false
}
</script>

<style scoped lang="less">
.item {
  align-items: center;
  margin: 24px 0;

  .label {
    width: var(--profile-label-width, 100px);
    color: #152844;
    font-weight: 600;
    font-size: 14px;
  }

  .logo-box {
    align-items: center;
    gap: 20px;
    flex: 1;
    min-width: 0;
  }

  .logo-frame {
    flex: none;
    width: 96px;
    height: 96px;
    padding: 3px;
    border-radius: 14px;
    background: linear-gradient(135deg, #91caff, #2f54eb);
    box-shadow: 0 4px 14px rgba(47, 84, 235, 0.16);
  }

  .logo {
    display: block;
    width: 100%;
    height: 100%;
    border: 3px solid #fff;
    border-radius: 11px;
    object-fit: cover;
    background: #f5f7fa;
  }

  .logo-actions {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .tip {
    max-width: 420px;
    margin: 0;
    color: #8a94a6;
    font-size: 12px;
    line-height: 18px;
  }
}
</style>
