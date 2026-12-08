<template>
  <a-modal
    v-model:visible="visibleModel"
    :title="title"
    :footer="null"
    :width="width"
    :body-style="{ maxHeight: '72vh', overflowY: 'auto' }"
  >
    <a-spin :spinning="loading">
      <div v-if="resume" class="resume-detail">
        <div class="rd-head">
          <a-avatar :size="72" :src="avatarUrl" class="rd-avatar">
            {{ displayName.charAt(0) }}
          </a-avatar>
          <div class="rd-head-info">
            <div class="rd-name-row">
              <div class="rd-name">{{ displayName }}</div>
              <slot name="headExtra" />
            </div>
            <div class="rd-line">
              <span class="rd-label">{{ resume.sex || '未知' }}</span>
              <span class="rd-label">{{ resume.education || '学历未知' }}</span>
              <span class="rd-label">{{ resume.school || '学校未知' }}</span>
              <span v-for="(t, i) in labelTitles" :key="'rt' + i" class="rd-label">{{ t }}</span>
            </div>
            <div class="rd-contact">
              <span>手机：{{ resume.mobile || '-' }}</span>
              <span>邮箱：{{ resume.email || '-' }}</span>
            </div>
          </div>
          <div class="rd-head-actions" v-if="$slots.headActions">
            <slot name="headActions" />
          </div>
        </div>

        <div class="rd-section-title">求职意向</div>
        <div class="rd-grid">
          <div><label>期望城市</label><span>{{ resume.intention_city || '-' }}</span></div>
          <div><label>期望薪酬</label><span>{{ resume.expect_salary || '-' }} K/月</span></div>
          <div><label>期望岗位</label><span>{{ resume.expect_jd || '-' }}</span></div>
        </div>

        <div class="rd-section-title">教育经历</div>
        <div v-if="toArr(resume.educations).length" class="rd-list">
          <div class="rd-item" v-for="(e, i) in toArr(resume.educations)" :key="'e' + i">
            <div class="rd-item-head">
              <span class="rd-strong">{{ e.school || '' }}</span>
              <span class="rd-muted">{{ e.major || '' }}</span>
              <span class="rd-time">{{ e.start || '' }} ~ {{ e.end || '' }}</span>
            </div>
            <div class="rd-sub">{{ e.degree || '' }}　{{ e.full_time === '是' ? '全日制' : e.full_time === '否' ? '非全日制' : '' }}</div>
          </div>
        </div>
        <div v-else class="rd-empty">暂无教育经历</div>

        <div class="rd-section-title">工作经历</div>
        <div v-if="toArr(resume.works).length" class="rd-list">
          <div class="rd-item" v-for="(w, i) in toArr(resume.works)" :key="'w' + i">
            <div class="rd-item-head">
              <span class="rd-strong">{{ w.company || '' }}</span>
              <span class="rd-muted">{{ w.title || '' }}</span>
              <span class="rd-time">{{ w.start || '' }} ~ {{ w.end || '' }}</span>
            </div>
            <div class="rd-desc">{{ w.desc || '' }}</div>
          </div>
        </div>
        <div v-else class="rd-empty">暂无工作经历</div>

        <div class="rd-section-title">项目经历</div>
        <div v-if="toArr(resume.projects).length" class="rd-list">
          <div class="rd-item" v-for="(p, i) in toArr(resume.projects)" :key="'p' + i">
            <div class="rd-item-head">
              <span class="rd-strong">{{ p.name || '' }}</span>
              <span class="rd-muted">{{ p.role || '' }}</span>
              <span class="rd-time">{{ p.start || '' }} ~ {{ p.end || '' }}</span>
            </div>
            <div class="rd-desc">{{ p.desc || '' }}</div>
          </div>
        </div>
        <div v-else class="rd-empty">暂无项目经历</div>

        <template v-if="attachmentUrl">
          <div class="rd-section-title">简历附件</div>
          <a :href="attachmentUrl" target="_blank" class="rd-file">点击查看 / 下载简历附件</a>
        </template>

        <slot name="footer" />
      </div>
      <a-empty v-else description="该用户暂无简历" />
    </a-spin>
  </a-modal>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { BASE_URL } from '/@/store/constants'

const props = withDefaults(defineProps<{
  visible: boolean
  resume: any
  loading?: boolean
  avatar?: string
  title?: string
  width?: number | string
}>(), {
  loading: false,
  avatar: '',
  title: '简历详情',
  width: 760,
})

const emit = defineEmits(['update:visible'])

const visibleModel = computed({
  get: () => props.visible,
  set: (value: boolean) => emit('update:visible', value),
})

const toArr = (x: any) => (Array.isArray(x) ? x : [])

const displayName = computed(() => {
  const r = props.resume
  if (!r) return '未填写姓名'
  return r.name || r.resume_name || r.username || '未填写姓名'
})

const labelTitles = computed(() => {
  const r = props.resume
  if (!r) return []
  return r.label_titles || r.resume_labels || []
})

const avatarUrl = computed(() => {
  const path = props.avatar || (props.resume && (props.resume.avatar || props.resume.user_avatar))
  if (!path) return ''
  if (path.startsWith('http')) return path
  return BASE_URL + (path.startsWith('/') ? path : '/upload/' + path)
})

const attachmentUrl = computed(() => {
  const r = props.resume
  if (!r) return ''
  const file = r.raw || r.cover || r.downloadUrl
  if (!file) return ''
  const url = typeof file === 'string' ? file : (file.url || file.path || '')
  if (!url) return ''
  if (url.startsWith('http')) return url
  return BASE_URL + (url.startsWith('/') ? url : '/upload/' + url)
})
</script>

<style scoped lang="less">
.resume-detail {
  text-align: left;

  .rd-head {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    text-align: left;

    .rd-avatar {
      flex: 0 0 72px;
      background: #4684e2;
      color: #fff;
      font-size: 26px;
      font-weight: 600;
    }
    .rd-head-info {
      flex: 1;
      min-width: 0;
    }
    .rd-name {
      font-size: 22px;
      font-weight: 700;
      color: #152844;
      text-align: left;
      line-height: 1.3;
    }
    .rd-line {
      margin-top: 8px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .rd-label {
      background: #eef3fb;
      color: #4684e2;
      border-radius: 4px;
      padding: 2px 10px;
      font-size: 13px;
    }
    .rd-contact {
      margin-top: 10px;
      color: #6f6f6f;
      font-size: 13px;
      display: flex;
      gap: 24px;
      justify-content: flex-start;
    }
  }

  .rd-section-title {
    font-size: 15px;
    font-weight: 700;
    color: #152844;
    text-align: left;
    margin: 20px 0 12px;
    padding-left: 10px;
    border-left: 3px solid #4684e2;
    line-height: 1.2;
  }

  .rd-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    label {
      display: block;
      color: #9aa7b3;
      font-size: 12px;
      margin-bottom: 4px;
    }
    span {
      color: #152844;
      font-size: 14px;
    }
  }

  .rd-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .rd-item {
    background: #f7f9fb;
    border-radius: 6px;
    padding: 12px 14px;
    .rd-item-head {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .rd-strong {
      font-weight: 600;
      color: #152844;
      font-size: 15px;
    }
    .rd-muted {
      color: #6f6f6f;
    }
    .rd-time {
      margin-left: auto;
      color: #9aa7b3;
      font-size: 13px;
    }
    .rd-sub {
      color: #4684e2;
      margin-top: 4px;
      font-size: 13px;
    }
    .rd-desc {
      margin-top: 6px;
      color: #555;
      font-size: 13px;
      white-space: pre-wrap;
    }
  }
  .rd-empty {
    color: #9aa7b3;
    font-size: 13px;
  }
  .rd-file {
    color: #4684e2;
  }
  .rd-name-row {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }
  .rd-head-actions {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 12px;
    flex: none;
  }
}
</style>
