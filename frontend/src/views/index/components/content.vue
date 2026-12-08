<template>
  <div class="home">
    <!-- 搜索 Hero（海报作为背景） -->
    <section class="hero">
      <div class="hero-bg">
        <HaibaoCarousel position="首页" />
      </div>
      <div class="hero-mask"></div>
      <div class="hero-inner">
        <h1 class="hero-title">XX集团招聘 · 求职服务AI平台</h1>
        <p class="hero-sub">汇聚海量真实职位，让每一次求职都更高效</p>
        <div class="search-box">
          <input v-model="keyword" @keyup.enter="doSearch" placeholder="搜索职位、公司或关键词" />
          <button @click="doSearch">搜索职位</button>
        </div>
        <div class="hot-words">
          <span class="hot-label">热门搜索：</span>
          <span class="hot-word" v-for="w in hotWords" :key="w" @click="quickSearch(w)">{{ w }}</span>
        </div>
      </div>
    </section>

    <div class="container">
      <!-- 热门岗位 -->
      <section class="block">
        <div class="block-head">
          <h2>热门岗位</h2>
          <span class="more" @click="goPost">查看全部职位 ›</span>
        </div>
        <a-spin :spinning="loadingHot">
          <div class="jd-grid">
            <div class="jd-card" v-for="item in hotJds" :key="item.id" @click="goDetail(item)">
              <div class="jd-top">
                <span class="jd-name">{{ item.title }}</span>
                <span class="jd-salary">{{ item.salary }}</span>
              </div>
              <div class="jd-meta">
                <span>{{ item.location }}</span>
                <span>{{ item.work_expe }}</span>
                <span>{{ item.education }}</span>
              </div>
              <div class="jd-company">
                <span class="company">{{ item.company_title }}</span>
                <span class="label" v-if="item.classification_title">{{ item.classification_title }}</span>
              </div>
            </div>
          </div>
          <div v-if="hotJds.length === 0 && !loadingHot" class="no-data">暂无数据</div>
        </a-spin>
      </section>

      <!-- 分公司职位 -->
      <section class="block">
        <div class="block-head">
          <h2>分公司职位</h2>
        </div>
        <a-spin :spinning="loadingCompany">
          <div class="company-list">
            <div class="company-card" v-for="grp in companyGroups" :key="grp.id">
              <div class="company-main">
                <div class="company-logo">{{ grp.title.slice(0, 1) }}</div>
                <div class="company-info">
                  <div class="company-name">
                    {{ grp.title }}
                    <span class="company-more" @click.stop="goCompany(grp)">查看更多 ›</span>
                  </div>
                  <div class="company-meta">
                    <span v-if="grp.hangye">{{ grp.hangye }}</span>
                    <span v-if="grp.guimo">{{ grp.guimo }}</span>
                    <span v-if="grp.location">{{ grp.location }}</span>
                  </div>
                  <div class="company-desc">{{ grp.description }}</div>
                </div>
              </div>
              <div class="company-jds">
                <div class="cjd" v-for="j in grp.jds" :key="j.id" @click="goDetail(j)">
                  <span class="cjd-name">{{ j.title }}</span>
                  <span class="cjd-salary">{{ j.salary }}</span>
                  <span class="cjd-loc">{{ j.location }}</span>
                </div>
                <div class="cjd empty" v-if="grp.jds.length === 0">暂无在招职位</div>
              </div>
            </div>
          </div>
          <div v-if="companyGroups.length === 0 && !loadingCompany" class="no-data">暂无数据</div>
        </a-spin>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listApi as listJdList } from '/@/api/index/jd'
import { listPublicApi as listCompanyListApi } from '/@/api/index/company'
import HaibaoCarousel from './haibao-carousel.vue'

const router = useRouter()
const keyword = ref('')
const hotWords = ['Java', 'Python', '前端', '产品经理', '人力资源', '销售']
const loadingHot = ref(false)
const loadingCompany = ref(false)
const hotJds = ref([])
const companyGroups = ref([])

onMounted(() => {
  getHotJds()
  getCompanyJds()
})

const doSearch = () => {
  const kw = keyword.value.trim()
  if (!kw) return
  router.push({ name: 'search', query: { keyword: kw } })
}
const quickSearch = (w) => {
  keyword.value = w
  doSearch()
}
const goPost = () => router.push({ name: 'jdList' })
const goCompany = (grp) => router.push({ name: 'companyDetail', params: { id: grp.id } })
const goDetail = (item) => {
  const text = router.resolve({ name: 'jdDetail', query: { id: item.id } })
  window.open(text.href, '_blank')
}

const getHotJds = () => {
  loadingHot.value = true
  listJdList({ sort: 'hot' }).then(res => {
    hotJds.value = res.data.slice(0, 8)
    loadingHot.value = false
  }).catch(() => { loadingHot.value = false })
}

const getCompanyJds = () => {
  loadingCompany.value = true
  listCompanyListApi({}).then(res => {
    const companies = res.data || []
    listJdList({}).then(r2 => {
      const map = {}
      ;(r2.data || []).forEach(it => {
        const cid = it.company
        if (cid == null) return
        if (!map[cid]) map[cid] = []
        if (map[cid].length < 4) map[cid].push(it)
      })
      companies.forEach(c => { c.jds = map[c.id] || [] })
      companyGroups.value = companies.slice(0, 6)
      loadingCompany.value = false
    }).catch(() => { loadingCompany.value = false })
  }).catch(() => { loadingCompany.value = false })
}
</script>

<style scoped lang="less">
.home {
  padding-top: 56px;
  background: #f5f9fb;
  min-height: 100vh;
  padding-bottom: 56px;
}

.hero {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #4684e2 0%, #6a5acd 100%);
  padding: 48px 24px 40px;
  text-align: center;
  color: #fff;

  /* 海报铺满 hero 作为背景，无海报时显示下层渐变 */
  .hero-bg {
    position: absolute;
    inset: 0;
    z-index: 0;

    :deep(.haibao-carousel) {
      max-width: none;
      height: 100%;
    }
    :deep(.haibao-stage) {
      height: 100% !important;
      border-radius: 0;
      box-shadow: none;
    }
  }

  /* 半透明遮罩保证文字可读；不拦截点击，使海报链接可点 */
  .hero-mask {
    position: absolute;
    inset: 0;
    z-index: 1;
    background: rgba(12, 26, 51, 0.42);
    pointer-events: none;
  }

  .hero-inner {
    position: relative;
    z-index: 2;
    pointer-events: none;

    .search-box,
    .hot-word {
      pointer-events: auto;
    }
  }

  .hero-title {
    font-size: 30px;
    font-weight: 700;
    margin: 0 0 12px;
    color: #fff;
  }
  .hero-sub {
    font-size: 15px;
    opacity: 0.9;
    margin: 0 0 28px;
    color: #fff;
  }
  .search-box {
    display: flex;
    max-width: 640px;
    margin: 0 auto;
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);

    input {
      flex: 1;
      border: none;
      outline: none;
      padding: 0 18px;
      height: 52px;
      font-size: 15px;
      color: #333;
    }
    button {
      width: 120px;
      border: none;
      background: #ff6a3d;
      color: #fff;
      font-size: 16px;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;
      &:hover {
        background: #ff5722;
      }
    }
  }
  .hot-words {
    margin-top: 18px;
    font-size: 13px;
    .hot-label {
      opacity: 0.85;
    }
    .hot-word {
      display: inline-block;
      margin: 0 10px;
      cursor: pointer;
      opacity: 0.95;
      &:hover {
        text-decoration: underline;
      }
    }
  }
}

.container {
  max-width: 1100px;
  margin: 0 auto;
  padding: 0 16px;
}

.block {
  background: #fff;
  border-radius: 8px;
  padding: 20px 24px 24px;
  margin-top: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);

  .block-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;

    h2 {
      font-size: 18px;
      font-weight: 600;
      color: #152844;
      margin: 0;
      padding-left: 10px;
      border-left: 4px solid #4684e2;
    }
    .more {
      font-size: 13px;
      color: #4684e2;
      cursor: pointer;
    }
  }
}

.jd-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;

  .jd-card {
    border: 1px solid #eef0f3;
    border-radius: 8px;
    padding: 16px;
    cursor: pointer;
    transition: all 0.2s;
    background: #fafbfc;

    &:hover {
      border-color: #4684e2;
      box-shadow: 0 4px 12px rgba(70, 132, 226, 0.15);
      transform: translateY(-2px);
    }
    .jd-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 10px;
      .jd-name {
        font-size: 15px;
        font-weight: 600;
        color: #222;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 150px;
      }
      .jd-salary {
        font-size: 15px;
        font-weight: 600;
        color: #fe574a;
        flex: none;
      }
    }
    .jd-meta {
      display: flex;
      gap: 12px;
      font-size: 12px;
      color: #888;
      margin-bottom: 12px;
    }
    .jd-company {
      display: flex;
      align-items: center;
      justify-content: space-between;
      .company {
        font-size: 13px;
        color: #555;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 130px;
      }
      .label {
        font-size: 11px;
        color: #4684e2;
        background: #eaf2ff;
        border-radius: 4px;
        padding: 2px 6px;
        flex: none;
      }
    }
  }
}

.company-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;

  .company-card {
    border: 1px solid #eef0f3;
    border-radius: 8px;
    padding: 18px 20px;
    background: #fafbfc;
    transition: all 0.2s;

    &:hover {
      border-color: #4684e2;
      box-shadow: 0 4px 12px rgba(70, 132, 226, 0.12);
    }
    .company-main {
      display: flex;
      align-items: center;
      gap: 14px;
      padding-bottom: 14px;
      border-bottom: 1px solid #f0f2f5;
      margin-bottom: 12px;
    }
    .company-logo {
      width: 48px;
      height: 48px;
      border-radius: 8px;
      background: linear-gradient(135deg, #4684e2, #6a5acd);
      color: #fff;
      font-size: 20px;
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
        font-size: 16px;
        font-weight: 600;
        color: #152844;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 10px;

        .company-more {
          font-size: 12px;
          font-weight: 400;
          color: #4684e2;
          cursor: pointer;

          &:hover {
            text-decoration: underline;
          }
        }
      }
      .company-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 12px;
        color: #888;
        margin-bottom: 6px;
      }
      .company-desc {
        font-size: 12px;
        color: #999;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }
    .company-jds {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px 24px;
      .cjd {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 6px 0;
        cursor: pointer;
        &:hover .cjd-name {
          color: #4684e2;
        }
        .cjd-name {
          font-size: 14px;
          color: #333;
          flex: 1;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .cjd-salary {
          font-size: 13px;
          color: #fe574a;
          font-weight: 500;
          flex: none;
        }
        .cjd-loc {
          font-size: 12px;
          color: #999;
          flex: none;
          width: 56px;
          text-align: right;
        }
        &.empty {
          color: #bbb;
          cursor: default;
          font-size: 13px;
        }
      }
    }
  }
}

.no-data {
  height: 120px;
  line-height: 120px;
  text-align: center;
  color: #999;
  font-size: 14px;
}

@media (max-width: 768px) {
  .jd-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .company-jds {
    grid-template-columns: 1fr !important;
  }
}
</style>
