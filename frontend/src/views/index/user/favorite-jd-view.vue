<template>
  <div class="fav-sheet">
    <div class="sheet-title">我的收藏</div>
    <div role="tablist" class="sheet-tabs"></div>
    <div class="sheet-body">
      <div class="fav-panel">
        <a-spin :spinning="fetching" style="min-height: 200px;">
          <div class="fav-rows">
            <div class="fav-row" v-for="job in favoriteState.items" :key="job.id">
              <!-- 左侧：职位信息 -->
              <JdBriefCard :jd="job" salary-fallback="面议" @detail="openJob">
                <template #tags="{ jd }">
                  <span v-if="jd.jd_type" class="tag jd-kind">{{ jd.jd_type }}</span>
                  <span v-if="jd.classification_title" class="tag">{{ jd.classification_title }}</span>
                  <span v-for="rt in (jd.recruit_type_titles || [])" :key="rt" class="tag recruit-kind">{{ rt }}</span>
                </template>
              </JdBriefCard>
              <!-- 右侧：公司信息，hover 浮现操作 -->
              <div class="company-card">
                <div class="company-badge">{{ (job.company_title || '?').slice(0, 1) }}</div>
                <div class="company-detail">
                  <div class="company-title-text">{{ job.company_title || '未知公司' }}</div>
                  <div class="company-sub">
                    <span v-if="job.company_hangye">{{ job.company_hangye }}</span>
                    <span v-if="job.company_guimo">{{ job.company_guimo }}</span>
                    <span v-if="job.company_location">{{ job.company_location }}</span>
                  </div>
                </div>
                <div class="row-actions">
                  <button class="chip-btn chip-link" @click.stop="openJob(job)">查看详情</button>
                  <button class="chip-btn chip-remove" @click.stop="unfavorite(job)">取消收藏</button>
                </div>
              </div>
            </div>

            <template v-if="favoriteState.items.length <= 0">
              <a-empty style="width: 100%; margin-top: 200px;" />
            </template>
          </div>
        </a-spin>
      </div>
    </div>
  </div>
</template>

<script setup>
import {message} from 'ant-design-vue';
import {getFavoriteJdListApi, removeFavoriteUserApi} from '/@/api/index/jd'
import {useUserStore} from "/@/store";
import JdBriefCard from '/@/views/index/components/jd-brief-card.vue';

const router = useRouter();
const userStore = useUserStore();

const fetching = ref(false)
const favoriteState = reactive({ items: [] })

const openJob = (record) => {
  const target = router.resolve({ name: 'jdDetail', query: { id: record.id } })
  window.open(target.href, '_blank')
}

const unfavorite = async (job) => {
  try {
    await removeFavoriteUserApi({ username: userStore.user_name, jdId: job.id })
    message.success('移除成功')
    await fetchFavorites()
  } catch (err) {
    console.log(err)
  }
}

const fetchFavorites = async () => {
  fetching.value = true
  try {
    const res = await getFavoriteJdListApi({ username: userStore.user_name })
    favoriteState.items = res.data || []
  } catch (err) {
    console.log(err.msg)
  } finally {
    fetching.value = false
  }
}

onMounted(fetchFavorites)
</script>

<style scoped lang="less">
.sheet-body {
  display: flex;
}

.fav-rows {
  display: flex;
  flex-direction: column;
  margin-top: 24px;

  .fav-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    padding: 18px 8px;
    border-bottom: 1px solid #f2f4f7;
    transition: background 0.15s;

    &:hover {
      background: #f7faff;
    }

    .company-card {
      position: relative;
      display: flex;
      align-items: center;
      gap: 12px;
      width: 300px;
      flex: none;

      .company-badge {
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

      .company-detail {
        flex: 1;
        min-width: 0;

        .company-title-text {
          font-size: 14px;
          color: #333;
          font-weight: 500;
          margin-bottom: 4px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .company-sub {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          font-size: 12px;
          color: #999;
        }
      }

      .row-actions {
        position: absolute;
        inset: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        background: rgba(255, 255, 255, 0.94);
        border-radius: 6px;
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.2s;
      }

      .chip-btn {
        flex: none;
        height: 34px;
        padding: 0 14px;
        background: #fff;
        border-radius: 17px;
        font-size: 13px;
        cursor: pointer;
        transition: all 0.2s;
      }

      .chip-link {
        border: 1px solid #4684e2;
        color: #4684e2;

        &:hover {
          background: #4684e2;
          color: #fff;
        }
      }

      .chip-remove {
        border: 1px solid #ff6a3d;
        color: #ff6a3d;

        &:hover {
          background: #ff6a3d;
          color: #fff;
        }
      }
    }

    &:hover .company-card .row-actions {
      opacity: 1;
      pointer-events: auto;
    }
  }
}

.fav-sheet {
  flex: 1;
  display: flex;
  flex-direction: column;

  .sheet-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    line-height: 24px;
    height: 24px;
    margin-bottom: 4px;
  }

  .sheet-tabs {
    position: relative;
    border-bottom: 1px solid #cedce4;
    height: 12px;
    line-height: 42px;
  }
}

.tag {
  font-size: 12px;
  color: #666;
  background: #f0f2f5;
  border-radius: 4px;
  padding: 1px 6px;

  &.jd-kind { color: #4684e2; background: #e8f1fd; }
  &.recruit-kind { color: #6a5acd; background: #f0ecfa; }
}
</style>