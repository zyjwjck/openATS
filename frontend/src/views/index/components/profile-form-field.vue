<template>
  <div class="item flex-view">
    <div class="label">{{ field.label }}</div>
    <div class="right-box">
      <textarea
        v-if="field.multiline"
        :value="modelValue"
        :placeholder="field.placeholder"
        :maxlength="field.maxLength"
        class="intro"
        @input="emitValue"
      />
      <input
        v-else
        type="text"
        :value="modelValue"
        :placeholder="field.placeholder"
        :maxlength="field.maxLength"
        class="input-dom"
        :class="{ 'web-input': field.webInput }"
        @input="emitValue"
      >
      <p v-if="field.tip" class="tip">{{ field.tip }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
interface ProfileField {
  key: string
  label: string
  placeholder?: string
  maxLength?: number
  multiline?: boolean
  webInput?: boolean
  tip?: string
}

defineProps<{ field: ProfileField; modelValue?: string }>()
const emit = defineEmits<{ 'update:modelValue': [string] }>()

function emitValue(event: Event) {
  emit('update:modelValue', (event.target as HTMLInputElement | HTMLTextAreaElement).value)
}
</script>

<style scoped lang="less">
.item {
  align-items: var(--profile-item-align, center);
  margin: 24px 0;

  .label {
    width: var(--profile-label-width, 100px);
    color: #152844;
    font-weight: 600;
    font-size: 14px;
  }

  .right-box {
    flex: 1;
    min-width: 0;
  }

  .input-dom,
  .intro {
    width: 100%;
    max-width: 520px;
    box-sizing: border-box;
    background: #f8fafb;
    border: none;
    outline: none;
    border-radius: 4px;
    font-size: 14px;
    color: #152844;
  }

  .input-dom {
    height: 40px;
    line-height: 40px;
    padding: 0 12px;
  }

  .intro {
    max-width: none;
    resize: none;
    padding: 8px 12px;
    height: 82px;
    line-height: 22px;
  }

  .tip {
    margin: 4px 0 0;
    font-size: 12px;
    line-height: 16px;
    color: #6f6f6f;
  }
}
</style>
