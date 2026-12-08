<template>
  <div class="privacy-consent">
    <div class="privacy-wrap">
      <a-checkbox
        class="privacy-checkbox"
        :checked="modelValue"
        @change="onCheckboxChange"
      />
      <span class="privacy-text">
        我已阅读并同意
        <a class="privacy-agree" @click.stop="openPolicy">隐私协议</a>
        ，使用本平台即视为同意上述协议
      </span>
    </div>
    <a-modal v-model:visible="policyOpen" title="隐私协议" width="640px">
      <a-textarea :value="policyText" :rows="20" readonly class="policy-textarea" />
      <template #footer>
        <div class="policy-footer">
          <span class="policy-version">版本 {{ PRIVACY_POLICY_VERSION }}</span>
          <a-button @click="policyOpen = false">取消</a-button>
          <a-button type="primary" @click="agree">我已阅读并同意</a-button>
        </div>
      </template>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { PRIVACY_POLICY_VERSION } from './privacy-policy'

const props = defineProps<{
  modelValue: boolean
  policyText: string
}>()
const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const policyOpen = ref(false)

const openPolicy = () => {
  policyOpen.value = true
}

const onCheckboxChange = (event: any) => {
  emit('update:modelValue', !!event?.target?.checked)
}

const agree = () => {
  emit('update:modelValue', true)
  policyOpen.value = false
}

defineExpose({ openPolicy })
</script>

<style scoped lang="less">
.privacy-consent {
  .privacy-wrap {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    width: 100%;
    margin-top: 2px;
  }

  .privacy-checkbox {
    flex-shrink: 0;
    line-height: 1;
    margin-top: 1px;
  }

  .privacy-text {
    flex: 1;
    min-width: 0;
    color: #1e1e1e;
    font-size: 13px;
    line-height: 1.7;
  }

  .privacy-agree {
    color: #4684e2;
    cursor: pointer;
  }

  .policy-textarea {
    font-size: 13px;
  }

  .policy-footer {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
  }

  .policy-version {
    margin-right: auto;
    color: #999;
    font-size: 12px;
  }
}
</style>
