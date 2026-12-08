<template>
  <div class="company-detail">
    <Header />
    <div class="container">


      <a-spin :spinning="loading">
        <template v-if="company">
          <!-- 公司头部 -->
          <section class="cd-header">
            <div class="cd-logo-bg" :style="logoStyle"></div>
            <div class="cd-head-card">
              <div class="cd-logo">
                <img v-if="logoUrl" :src="logoUrl" alt="logo" />
                <span v-else>{{ (company.title || '?').slice(0, 1) }}</span>
              </div>
              <div class="cd-head-info">
                <h1 class="cd-name">{{ company.title || '未知公司' }}</h1>
                <div class="cd-labels">
                  <span class="cd-label" v-if="company.hangye">{{ company.hangye }}</span>
                  <span class="cd-label" v-if="company.guimo">{{ company.guimo }}</span>
                  <span class="cd-label" v-if="company.location">{{ company.location }}</span>
                </div>
                <div class="cd-desc">{{ company.description || '暂无公司介绍' }}</div>
              </div>
              <div class="cd-stat">
                <div class="cd-stat-num">{{ jds.length }}</div>
                <div class="cd-stat-label">在招职位</div>
              </div>
            </div>
          </section>

          <div class="cd-body">
            <!-- 公司信息整行：公司介绍 + 公司基本信息，同一大框内（位于标题与岗位列表之间） -->
            <section class="cd-info-box">
              <div class="cd-info-left">
                <div class="cd-aside-title">公司介绍</div>
                <div class="cd-intro-side">{{ company.description || '暂无公司介绍' }}</div>
              </div>
              <div class="cd-info-right">
                <div class="cd-aside-title">公司基本信息</div>
                <ul class="cd-info">
                  <li v-if="company.hangye"><span>行业</span><b>{{ company.hangye }}</b></li>
                  <li v-if="company.guimo"><span>规模</span><b>{{ company.guimo }}</b></li>
                  <li v-if="company.location"><span>地点</span><b>{{ company.location }}</b></li>
                  <li><span>在招职位</span><b>{{ jds.length }} 个</b></li>
                </ul>
              </div>
            </section>

            <!-- 在招职位（整行，支持搜索筛选） -->
            <section class="cd-block">
              <div class="cd-block-title">
                在招职位
                <span class="cd-count" v-if="filteredJds.length">（{{ filteredJds.length }}）</span>
              </div>
              <div class="cd-filter">
                <a-input
                  v-model:value="jdKeyword"
                  placeholder="搜索职位名称"
                  allow-clear
                  class="f-input"
                />
                <a-select
                  v-model:value="jdLocation"
                  placeholder="工作地点"
                  allow-clear
                  class="f-select"
                >
                  <a-select-option v-for="o in locationOptions" :key="o" :value="o">{{ o }}</a-select-option>
                </a-select>
                <a-select
                  v-model:value="jdEducation"
                  placeholder="学历要求"
                  allow-clear
                  class="f-select"
                >
                  <a-select-option v-for="o in educationOptions" :key="o" :value="o">{{ o }}</a-select-option>
                </a-select>
                <a-button @click="resetJdFilter">重置</a-button>
              </div>
              <div class="cd-jd-list">
                <div
                  class="cd-jd"
                  v-for="j in filteredJds"
                  :key="j.id"
                  @click="goDetail(j)"
                >
                  <div class="cd-jd-top">
                    <span class="cd-jd-name">{{ j.title }}</span>
                    <span class="cd-jd-salary">{{ j.salary }}</span>
                  </div>
                  <div class="cd-jd-meta">
                    <span v-if="j.location">{{ j.location }}</span>
                    <span v-if="j.work_expe">{{ j.work_expe }}</span>
                    <span v-if="j.education">{{ j.education }}</span>
                    <span v-if="j.classification_title" class="cd-jd-class">{{ j.classification_title }}</span>
                  </div>
                </div>
                <div class="cd-jd-empty" v-if="jds.length === 0">该公司暂无在招职位</div>
                <div class="cd-jd-empty" v-else-if="filteredJds.length === 0">没有符合条件的职位</div>
              </div>
            </section>
          </div>
        </template>

        <a-empty v-else-if="!loading" description="未找到该公司" />
      </a-spin>
    </div>
    <Footer />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { detailApi, listPublicApi } from '/@/api/index/company'
import { listApi as listJdList } from '/@/api/index/jd'
import { BASE_URL } from '/@/store/constants'
import Footer from '/@/views/index/components/footer.vue'
import Header from '/@/views/index/components/header.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const company = ref(null)
const jds = ref([])

const logoUrl = computed(() => {
  const value = company.value && company.value.logo
  if (!value) return ''
  if (/^(https?:|data:|blob:)/i.test(value)) return value
  return BASE_URL + (value.startsWith('/') ? value : '/upload/' + value)
})
const logoStyle = computed(() => (logoUrl.value ? { backgroundImage: `url(${logoUrl.value})` } : {}))

// 在招职位搜索筛选（前端过滤，按公司职位量较小）
const jdKeyword = ref('')
const jdLocation = ref(undefined)
const jdEducation = ref(undefined)
const locationOptions = computed(() => [...new Set(jds.value.map((j) => j.location).filter(Boolean))])
const educationOptions = computed(() => [...new Set(jds.value.map((j) => j.education).filter(Boolean))])
const filteredJds = computed(() => {
  const kw = jdKeyword.value.trim().toLowerCase()
  return jds.value.filter((j) => {
    if (kw && !(j.title || '').toLowerCase().includes(kw)) return false
    if (jdLocation.value && j.location !== jdLocation.value) return false
    if (jdEducation.value && j.education !== jdEducation.value) return false
    return true
  })
})
const resetJdFilter = () => {
  jdKeyword.value = ''
  jdLocation.value = undefined
  jdEducation.value = undefined
}

onMounted(() => {
  getDetail()
})

const getDetail = () => {
  const id = route.params.id
  if (!id) return
  loading.value = true
  detailApi({ id })
    .then((res) => {
      if (res.code === 0 && res.data) {
        company.value = res.data
        return listJdList({ company: id, sort: 'recent' })
      }
      company.value = null
      return Promise.resolve({ data: [] })
    })
    .then((r2) => {
      const list = (r2 && r2.data) || []
      jds.value = list
    })
    .catch(() => {
      company.value = null
    })
    .finally(() => {
      loading.value = false
    })
}

const goBack = () => router.push({ name: 'portal' })
const goDetail = (item) => {
  const text = router.resolve({ name: 'jdDetail', query: { id: item.id } })
  window.open(text.href, '_blank')
}
</script>

<style scoped lang="less">
.company-detail {
  padding-top: 56px;
  background: #f5f9fb;
  min-height: 100vh;
  padding-bottom: 56px;
}

.container {
  max-width: 1100px;
  margin: 0 auto;
  padding: 16px;
}

.back {
  font-size: 14px;
  color: #4684e2;
  cursor: pointer;
  margin-bottom: 16px;

  &:hover {
    text-decoration: underline;
  }
}

.cd-header {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  overflow: hidden;

  .cd-logo-bg {
    height: 150px;
    background: linear-gradient(135deg, #4684e2 0%, #6a5acd 100%);
    background-size: cover;
    background-position: center;
  }
  .cd-head-card {
    position: relative;
    display: flex;
    align-items: flex-end;
    gap: 18px;
    padding: 0 24px 22px;

    .cd-logo {
      width: 88px;
      height: 88px;
      margin-top: -36px;
      border-radius: 14px;
      background: #fff;
      color: #4684e2;
      font-size: 36px;
      font-weight: 700;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      border: 3px solid #fff;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18);
      flex: none;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
    }
    .cd-head-info {
      flex: 1;
      min-width: 0;
      padding-top: 14px;

      .cd-name {
        font-size: 24px;
        font-weight: 700;
        color: #152844;
        margin: 0 0 10px;
      }
      .cd-labels {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 10px;

        .cd-label {
          background: #eef3fb;
          color: #4684e2;
          border-radius: 4px;
          padding: 3px 10px;
          font-size: 13px;
        }
      }
      .cd-desc {
        font-size: 14px;
        color: #6f6f6f;
        line-height: 1.6;
      }
    }
    .cd-stat {
      flex: none;
      text-align: center;
      padding: 14px 4px 0 18px;
      border-left: 1px solid #eee;

      .cd-stat-num {
        font-size: 28px;
        font-weight: 700;
        color: #4684e2;
        line-height: 1.1;
      }
      .cd-stat-label {
        font-size: 13px;
        color: #999;
        margin-top: 4px;
      }
    }
  }
}

.cd-body {
  display: block;
  margin-top: 16px;
}

.cd-block {
  background: #fff;
  border-radius: 10px;
  padding: 20px 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);

  .cd-block-title {
    font-size: 17px;
    font-weight: 600;
    color: #152844;
    padding-left: 10px;
    border-left: 4px solid #4684e2;
    margin-bottom: 16px;

    .cd-count {
      font-size: 13px;
      color: #999;
      font-weight: 400;
    }
  }
  .cd-filter {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 16px;

    .f-input {
      width: 220px;
    }
    .f-select {
      width: 150px;
    }
  }
  .cd-intro-side {
    font-size: 14px;
    color: #555;
    line-height: 1.8;
    white-space: pre-wrap;
  }
}

.cd-jd-list {
  display: flex;
  flex-direction: column;

  .cd-jd {
    border-bottom: 1px solid #f0f2f5;
    padding: 14px 8px;
    cursor: pointer;
    transition: background 0.2s;

    &:hover {
      background: #f7faff;
    }
    &:last-child {
      border-bottom: none;
    }
    .cd-jd-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;

      .cd-jd-name {
        font-size: 16px;
        font-weight: 600;
        color: #222;
      }
      .cd-jd-salary {
        font-size: 16px;
        font-weight: 600;
        color: #fe574a;
        flex: none;
      }
    }
    .cd-jd-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      font-size: 13px;
      color: #888;

      .cd-jd-class {
        color: #4684e2;
        background: #eaf2ff;
        border-radius: 4px;
        padding: 1px 8px;
      }
    }
  }
  .cd-jd-empty {
    color: #999;
    font-size: 14px;
    padding: 20px 8px;
  }
}

.cd-info-box {
  display: flex;
  gap: 28px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  padding: 20px 24px;
  margin-bottom: 16px;

  .cd-info-left {
    flex: 1;
    min-width: 0;
  }
  .cd-info-right {
    flex: none;
    width: 360px;
    border-left: 1px solid #eee;
    padding-left: 28px;
  }
  .cd-aside-title {
    font-size: 15px;
    font-weight: 600;
    color: #152844;
    padding-left: 8px;
    border-left: 3px solid #4684e2;
    margin-bottom: 14px;
  }
  .cd-intro-side {
    font-size: 14px;
    color: #555;
    line-height: 1.8;
    white-space: pre-wrap;
  }
  .cd-info {
    list-style: none;
    margin: 0;
    padding: 0;

    li {
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      padding: 8px 0;
      border-bottom: 1px dashed #eee;

      span {
        color: #999;
      }
      b {
        color: #333;
        font-weight: 600;
      }
    }
  }
}

@media (max-width: 860px) {
  .cd-info-box {
    flex-direction: column;
  }
  .cd-info-right {
    width: 100%;
    border-left: none;
    padding-left: 0;
    border-top: 1px solid #eee;
    padding-top: 16px;
    margin-top: 4px;
  }
}
</style>
