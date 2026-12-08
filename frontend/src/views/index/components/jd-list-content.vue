<template>
  <div class="portal-body">
    <HaibaoCarousel v-if="showAd" :position="haibaoPosition" class="list-haibao" />

    <!-- 顶部搜索条（风格） -->
    <div class="search-strip">
      <a-select
        v-model:value="searchState.location"
        class="city-select"
        :options="cityOptions"
        placeholder="城市"
        @change="triggerSearch"
      />
      <span class="divider-line"></span>
      <input
        v-model="searchState.keyword"
        class="search-field"
        placeholder="搜索职位名称、公司"
        @keyup.enter="triggerSearch"
      />
      <button class="search-action" @click="triggerSearch">搜索</button>
    </div>

    <div class="portal-row">
      <!-- 左侧筛选 -->
      <div class="side-panel">
        <div class="side-section">
          <h4>岗位分类</h4>
          <a-tree
            :tree-data="searchState.cData"
            :selected-keys="searchState.selectedKeys"
            @select="onCategorySelect"
          />
        </div>
        <div class="side-section">
          <h4>热门标签</h4>
          <div class="label-view label-flex-view">
            <span
              class="label"
              :class="{'label-select': searchState.selectLabelId===item.id}"
              v-for="item in searchState.labelData"
              :key="item.id"
              @click="pickLabel(item.id)"
            >{{ item.title }}</span>
          </div>
        </div>

        <div class="side-section">
          <h4>筛选</h4>
          <div class="filter-view">
            <div class="filter-item">
              <span class="filter-label">学历</span>
              <a-select v-model:value="searchState.education" :options="eduOptions" allow-clear placeholder="不限" @change="triggerSearch" />
            </div>
            <div class="filter-item">
              <span class="filter-label">年龄</span>
              <a-select v-model:value="searchState.age" :options="ageOptions" allow-clear placeholder="不限" @change="triggerSearch" />
            </div>
            <div class="filter-item">
              <span class="filter-label">岗位类型</span>
              <a-select v-model:value="searchState.jd_type" :options="jdTypeOptions" allow-clear placeholder="不限" @change="triggerSearch" />
            </div>
            <div class="filter-item">
              <span class="filter-label">招聘类型</span>
              <a-select v-model:value="searchState.recruitTypes" mode="multiple" :options="recruitTypeOptions" allow-clear placeholder="全部" @change="triggerSearch" />
            </div>
            <div class="filter-item">
              <span class="filter-label">薪资(k)</span>
              <a-select v-model:value="searchState.salary" :options="salaryOptions" allow-clear placeholder="不限" @change="triggerSearch" />
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧列表 -->
      <div class="job-panel">
        <div class="sort-bar flex-view">
          <div class="sort-tabs">
            <span
              class="tab"
              :class="searchState.switchSortTabIndex===index? 'tab-select':''"
              v-for="(item,index) in searchState.tabData"
              :key="index"
              @click="switchSortTab(index)"
            >{{ item }}</span>
            <span :style="{left: searchState.tabUnderLeft + 'px'}" class="tab-underline"></span>
          </div>
          <span class="result-count">共 {{ searchState.total }} 个职位</span>
        </div>

        <a-spin :spinning="searchState.loading" style="min-height: 200px;">
          <div class="job-cards flex-view">
            <div class="job-row" v-for="item in searchState.pageData" :key="item.id" @click="openJobDetail(item)">
              <!-- 左侧：职位信息 -->
              <div class="jd-main">
                <div class="jd-title-row">
                  <span class="jd-name">{{ item.title }}</span>
                  <span class="salary">{{ item.salary || '面议' }}</span>
                </div>
                <div class="jd-meta">
                  <span v-if="item.location">{{ item.location }}</span>
                  <span v-if="item.work_expe">{{ item.work_expe }}</span>
                  <span v-if="item.education">{{ item.education }}</span>
                  <span v-if="item.jd_type" class="cls jd-type">{{ item.jd_type }}</span>
                  <span v-if="item.classification_title" class="cls">{{ item.classification_title }}</span>
                  <span v-for="rt in (item.recruit_type_titles || [])" :key="rt" class="cls recruit-type">{{ rt }}</span>
                </div>
              </div>
              <!-- 右侧：公司信息 -->
              <div class="company-main">
                <div class="company-logo">{{ (item.company_title || '?').slice(0, 1) }}</div>
                <div class="company-info">
                  <div class="company-name">{{ item.company_title || '未知公司' }}</div>
                  <div class="company-meta">
                    <span v-if="item.company_hangye">{{ item.company_hangye }}</span>
                    <span v-if="item.company_guimo">{{ item.company_guimo }}</span>
                    <span v-if="item.company_location">{{ item.company_location }}</span>
                  </div>
                </div>
              </div>
              <!-- 操作按钮 -->
              <div class="sub-actions">
                <button class="apply-btn" @click.stop="openJobDetail(item)">查看详情</button>
                <button class="apply-btn submit-btn" @click.stop="applyJd(item)">投递简历</button>
              </div>
            </div>
            <div v-if="searchState.pageData.length <= 0 && !searchState.loading" class="no-data">暂无符合条件的职位</div>
          </div>
        </a-spin>

        <div class="page-view">
          <a-pagination
            v-model="searchState.page"
            size="small"
            @change="gotoPage"
            :hideOnSinglePage="true"
            :defaultPageSize="searchState.pageSize"
            :total="searchState.total"
            :showSizeChanger="false"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { listApi as listClassificationList } from '/@/api/index/classification'
import { listApi as listLabelList } from '/@/api/index/label'
import { listApi as listRecruitTypeList } from '/@/api/index/recruit_type'
import { listApi as listJdList } from '/@/api/index/jd'
import { applyJd } from '/@/utils/apply-jd'
import HaibaoCarousel from './haibao-carousel.vue'

const props = defineProps({
  showAd: { type: Boolean, default: false },
})

const router = useRouter()
const route = useRoute()

const haibaoPosition = computed(() => {
  const rt = String(route.query.recruit_type || '')
  if (rt === '校招') return '校招'
  if (rt === '社招') return '社招'
  return '全部'
})

const cityOptions = [
  { label: '全国', value: '' },
  { label: '北京', value: '北京' },
  { label: '上海', value: '上海' },
  { label: '广州', value: '广州' },
  { label: '深圳', value: '深圳' },
  { label: '杭州', value: '杭州' },
  { label: '成都', value: '成都' },
  { label: '武汉', value: '武汉' },
  { label: '南京', value: '南京' },
  { label: '西安', value: '西安' },
]

const eduOptions = ['不限', '高中', '中专', '专科', '本科', '硕士', '博士'].map(v => ({ label: v, value: v }))
const ageOptions = ['不限', '18-25', '25-35', '35-45', '45岁以上'].map(v => ({ label: v, value: v }))
const jdTypeOptions = ['全职', '兼职', '实习', '实习生', '临时'].map(v => ({ label: v, value: v }))
const recruitTypeOptions = reactive([])
const salaryOptions = ['不限', '0-10', '10-20', '20-30', '30-50', '50-100', '100+'].map(v => ({
  label: v === '不限' ? '不限' : (v === '100+' ? '100k以上' : v + 'k'),
  value: v,
}))

const searchState = reactive({
  keyword: route.query.keyword ? String(route.query.keyword) : '',
  location: '',
  cData: [],
  selectedKeys: ['-1'],
  labelData: [],
  selectLabelId: -1,
  education: '',
  age: '',
  jd_type: '',
  recruitTypes: route.query.recruit_type ? [String(route.query.recruit_type)] : [],
  salary: '',
  loading: false,

  tabData: ['综合排序', '最新', '最热'],
  switchSortTabIndex: 0,
  tabUnderLeft: 16,

  pageData: [],
  jdData: [],
  page: 1,
  total: 0,
  pageSize: 15,
})

onMounted(() => {
  loadSidePanels()
  fetchJobList()
})

watch(() => route.query.recruit_type, (v) => {
  searchState.recruitTypes = v ? [String(v)] : []
  searchState.page = 1
  fetchJobList()
})

watch(() => route.query.keyword, (v) => {
  searchState.keyword = v ? String(v) : ''
  searchState.page = 1
  fetchJobList()
})

const loadSidePanels = () => {
  searchState.cData.push({ key: '-1', title: '全部' })
  listClassificationList().then(res => {
    res.data.forEach(item => {
      item.key = item.id
      searchState.cData.push(item)
    })
  })
  // 岗位标签筛选：仅取 type=label 的词条，避免混入简历状态/技能标签
  listLabelList({ type: 'label' }).then(res => {
    searchState.labelData = res.data
  })
  listRecruitTypeList({}).then(res => {
    recruitTypeOptions.splice(0, recruitTypeOptions.length)
    res.data.forEach(t => {
      recruitTypeOptions.push({ label: t.title, value: t.title })
    })
    // 选项加载完成后，按 URL 参数恢复选中态，避免 Select 在空选项时被清空
    const v = route.query.recruit_type ? String(route.query.recruit_type) : ''
    if (v && !searchState.recruitTypes.length) {
      searchState.recruitTypes = [v]
    }
  })
}

const collectQueryParams = () => {
  const p = {}
  if (searchState.keyword) p.keyword = searchState.keyword
  if (searchState.location) p.location = searchState.location
  if (searchState.selectLabelId !== -1) {
    p.label = searchState.selectLabelId
  } else {
    const k = searchState.selectedKeys[0]
    if (k && k !== '-1') p.c = k
  }
  if (searchState.education && searchState.education !== '不限') p.education = searchState.education
  if (searchState.age && searchState.age !== '不限') p.age = searchState.age
  if (searchState.jd_type) p.jd_type = searchState.jd_type
  // 招聘类型：优先取筛选面板选中值；若被异步选项重置则从 URL 兜底
  const recruit = (searchState.recruitTypes && searchState.recruitTypes.length)
    ? searchState.recruitTypes.join(',')
    : (route.query.recruit_type ? String(route.query.recruit_type) : '')
  if (recruit) p.recruit_type = recruit
  if (searchState.salary && searchState.salary !== '不限') p.salary = searchState.salary
  const sortArr = ['recommend', 'recent', 'hot']
  p.sort = sortArr[searchState.switchSortTabIndex]
  return p
}

const triggerSearch = () => {
  fetchJobList()
}

const onCategorySelect = (selectedKeys) => {
  searchState.selectedKeys = selectedKeys
  searchState.selectLabelId = -1
  fetchJobList()
}

const pickLabel = (id) => {
  searchState.selectedKeys = []
  searchState.selectLabelId = id
  fetchJobList()
}

const switchSortTab = (index) => {
  searchState.switchSortTabIndex = index
  searchState.tabUnderLeft = 16 + index * 76
  fetchJobList()
}

const gotoPage = (page) => {
  searchState.page = page
  const start = (searchState.page - 1) * searchState.pageSize
  searchState.pageData = searchState.jdData.slice(start, start + searchState.pageSize)
}

const fetchJobList = () => {
  searchState.loading = true
  listJdList(collectQueryParams()).then(res => {
    searchState.loading = false
    searchState.jdData = res.data || []
    searchState.total = searchState.jdData.length
    gotoPage(1)
  }).catch(err => {
    console.log(err)
    searchState.loading = false
  })
}

const openJobDetail = (item) => {
  const text = router.resolve({ name: 'jdDetail', query: { id: item.id } })
  window.open(text.href, '_blank')
}
</script>

<style scoped lang="less">
.portal-body {
  max-width: 1100px;
  margin: 88px auto 40px;
  padding: 0 12px;
}

.list-haibao {
  margin-bottom: 20px;
}

/* 顶部搜索条 */
.search-strip {
  display: flex;
  align-items: center;
  background: #fff;
  border: 2px solid #4684e2;
  border-radius: 8px;
  height: 52px;
  padding: 0 8px 0 16px;
  margin-bottom: 20px;
  box-shadow: 0 4px 16px rgba(70, 132, 226, 0.12);

  .city-select {
    width: 110px;
    flex: none;
  }
  .divider-line {
    width: 1px;
    height: 24px;
    background: #e3e8ef;
    margin: 0 12px;
  }
  .search-field {
    flex: 1;
    border: 0;
    outline: none;
    font-size: 15px;
    color: #152844;
    background: transparent;
  }
  .search-action {
    width: 96px;
    height: 38px;
    background: #4684e2;
    color: #fff;
    border: 0;
    border-radius: 6px;
    font-size: 15px;
    cursor: pointer;
    transition: background 0.2s;

    &:hover {
      background: #3a72c9;
    }
  }
}

.portal-row {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}

.side-panel {
  width: 220px;
  flex: none;
  background: #fff;
  border-radius: 8px;
  padding: 4px 16px;
}

.job-panel {
  flex: 1;
  min-width: 0;
  background: #fff;
  border-radius: 8px;
  padding: 16px 20px;
}

.side-section {
  border-bottom: 1px solid #eef0f3;
  padding: 16px 0;

  &:last-child {
    border-bottom: 0;
  }
}

h4 {
  color: #152844;
  font-weight: 600;
  font-size: 15px;
  margin: 0 0 12px;
}

.label-view {
  display: flex;
  flex-wrap: wrap;
  margin-top: 4px;
}

.label {
  background: #fff;
  border: 1px solid #a1adc6;
  box-sizing: border-box;
  border-radius: 16px;
  height: 24px;
  line-height: 22px;
  padding: 0 10px;
  margin: 8px 8px 0 0;
  font-size: 12px;
  cursor: pointer;
  color: #152833;
  transition: all 0.2s;

  &:hover {
    background: #4684e3;
    color: #fff;
    border-color: #4684e3;
  }
}

.label-select {
  background: #4684e3;
  color: #fff;
  border-color: #4684e3;
}

.sort-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 44px;
  border-bottom: 1px solid #eef0f3;
  margin-bottom: 12px;

  .sort-tabs {
    position: relative;
    display: flex;
    gap: 28px;
    font-size: 14px;
    color: #888;

    .tab {
      cursor: pointer;
      transition: color 0.2s;

      &:hover {
        color: #152844;
      }
    }
    .tab-select {
      color: #152844;
      font-weight: 600;
    }
    .tab-underline {
      position: absolute;
      bottom: -1px;
      width: 24px;
      height: 3px;
      background: #4684e2;
      transition: left 0.2s;
    }
  }
  .result-count {
    font-size: 13px;
    color: #999;
  }
}

.job-cards {
  display: flex;
  flex-direction: column;

  .job-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    padding: 18px 8px;
    border-bottom: 1px solid #f2f4f7;
    cursor: pointer;
    transition: background 0.15s;

    &:hover {
      background: #f7faff;
    }

    .jd-main {
      flex: 1;
      min-width: 0;

      .jd-title-row {
        display: flex;
        align-items: baseline;
        gap: 12px;
        margin-bottom: 8px;

        .jd-name {
          font-size: 17px;
          font-weight: 600;
          color: #152844;

          &:hover {
            color: #4684e2;
          }
        }
        .salary {
          font-size: 16px;
          font-weight: 600;
          color: #fe574a;
        }
      }
      .jd-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 8px 16px;
        font-size: 13px;
        color: #666;

        .cls {
          color: #4684e2;
          background: #eef4ff;
          padding: 1px 8px;
          border-radius: 4px;
        }
      }
    }

    .company-main {
      display: flex;
      align-items: center;
      gap: 12px;
      width: 260px;
      flex: none;

      .company-logo {
        width: 42px;
        height: 42px;
        border-radius: 8px;
        background: linear-gradient(135deg, #4684e2, #6a5acd);
        color: #fff;
        font-size: 18px;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        flex: none;
      }
      .company-info {
        flex: 1;
        min-width: 0;

        .company-name {
          font-size: 14px;
          color: #333;
          font-weight: 500;
          margin-bottom: 4px;
          text-overflow: ellipsis;
          overflow: hidden;
          white-space: nowrap;
        }
        .company-meta {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          font-size: 12px;
          color: #999;
        }
      }
    }

    .sub-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex: none;

      .apply-btn {
        flex: none;
        width: 88px;
        height: 34px;
        border: 1px solid #4684e2;
        color: #4684e2;
        background: #fff;
        border-radius: 17px;
        font-size: 13px;
        cursor: pointer;
        transition: all 0.2s;

        &:hover {
          background: #4684e2;
          color: #fff;
        }
      }

      .submit-btn {
        background: #4684e2;
        color: #fff;

        &:hover {
          background: #3373cd;
          border-color: #3373cd;
        }
      }
    }
  }

  .no-data {
    padding: 60px 0;
    text-align: center;
    color: #999;
    font-size: 15px;
  }
}

.page-view {
  text-align: center;
  margin-top: 24px;
}

.filter-view {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-top: 4px;

  .filter-item {
    display: flex;
    align-items: center;
    gap: 8px;

    .filter-label {
      width: 56px;
      flex: none;
      font-size: 13px;
      color: #666;
    }

    :deep(.ant-select) {
      flex: 1;
    }
  }
}

.jd-type {
  background: #fff4e6 !important;
  color: #fa8c16 !important;
  border: 1px solid #ffd591 !important;
}

.recruit-type {
  background: #f6ffed !important;
  color: #52c41a !important;
  border: 1px solid #b7eb8f !important;
}
</style>
