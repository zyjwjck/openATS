<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { message } from 'ant-design-vue'
import { dashboardSysInfoApi } from '/@/api/admin/dashboard'

const sys = ref<any>({})
const loading = ref(false)

const envItems = [
  { key: 'os', label: '操作系统' },
  { key: 'pythonVersion', label: 'Python 版本' },
  { key: 'djangoVersion', label: 'Django 版本' },
  { key: 'drfVersion', label: 'DRF 版本' },
  { key: 'database', label: '数据库' },
  { key: 'hostname', label: '主机名' },
  { key: 'serverTime', label: '服务器时间' },
  { key: 'serverUptime', label: '运行时长' },
  { key: 'installedApps', label: '已安装应用' },
]

// 字节数转可读单位（KB/MB/GB/TB）
const formatBytes = (bytes: any) => {
  const n = Number(bytes)
  if (!Number.isFinite(n) || n < 0) return '-'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  let i = 0
  let value = n
  while (value >= 1024 && i < units.length - 1) {
    value /= 1024
    i++
  }
  const digits = i === 0 ? 0 : value >= 100 ? 0 : 1
  return `${value.toFixed(digits)} ${units[i]}`
}

// 占用率配色：超过 90% 红、超过 80% 黄，否则默认蓝
const percentColor = (percent: any) => {
  const p = Number(percent) || 0
  if (p > 90) return '#f5222d'
  if (p > 80) return '#faad14'
  return '#1772f6'
}

onMounted(async () => {
  loading.value = true
  try {
    const res = await dashboardSysInfoApi({})
    sys.value = res?.data || {}
  } catch (err: any) {
    message.warn(err?.msg || '系统信息加载失败')
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="sys-info">
    <h2>系统负载</h2>
    <a-spin :spinning="loading">
      <a-row :gutter="[16, 16]">
        <a-col :xs="24" :md="6">
          <a-card title="CPU 使用率">
            <a-progress :percent="Number(sys.cpu || 0)" :stroke-color="percentColor(sys.cpu)" status="active" />
            <p class="desc">逻辑核心 {{ sys.cpuCount || '-' }} 核</p>
          </a-card>
        </a-col>
        <a-col :xs="24" :md="6">
          <a-card title="内存使用率">
            <a-progress :percent="Number(sys.memPercent || 0)" :stroke-color="percentColor(sys.memPercent)" status="active" />
            <p class="desc">{{ formatBytes(sys.memUsed) }} / {{ formatBytes(sys.memTotal) }}（可用 {{ formatBytes(sys.memAvail) }}）</p>
          </a-card>
        </a-col>
        <a-col :xs="24" :md="6">
          <a-card title="磁盘使用率">
            <a-progress :percent="Number(sys.diskPercent || 0)" :stroke-color="percentColor(sys.diskPercent)" status="active" />
            <p class="desc">{{ formatBytes(sys.diskUsed) }} / {{ formatBytes(sys.diskTotal) }}（{{ sys.diskMount || '-' }} {{ sys.diskFstype || '-' }}）</p>
          </a-card>
        </a-col>
        <a-col :xs="24" :md="6">
          <a-card title="进程数量">
            <p class="desc">系统进程数：{{ sys.processCount ?? '-' }}</p>
          </a-card>
        </a-col>
      </a-row>

      <h2 class="section">服务器信息</h2>
      <a-card>
        <a-descriptions :column="3" :label-style="{ width: '120px' }" size="middle">
          <a-descriptions-item v-for="item in envItems" :key="item.key" :label="item.label">
            {{ sys[item.key] || '-' }}
          </a-descriptions-item>
        </a-descriptions>
      </a-card>
    </a-spin>
  </div>
</template>

<style scoped>
h2 {
  margin: 0 0 16px;
  font-size: 20px;
  color: #152844;
}
.section {
  margin-top: 28px;
}
.desc {
  margin: 8px 0 0;
  font-size: 13px;
  color: #6f6f6f;
}
</style>