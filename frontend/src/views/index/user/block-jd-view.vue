<template>
  <div class="blocked-panel">
    <div class="header-row">
      <span class="header-title">我的屏蔽岗位</span>
    </div>
    <div role="tablist" class="tab-strip"></div>
    <div class="panel-body">
      <div class="blocked-jd-grid">
        <a-spin :spinning="fetching" style="min-height: 200px;">
          <div class="card-flow">
            <div class="card-item" v-for="item in blockedList" :key="item.id">
              <JdBriefCard :jd="item" variant="compact" @detail="openDetail" />
              <button class="unblock-chip" @click.stop="removeBlock(item)">取消屏蔽</button>
            </div>
            <template v-if="!blockedList || blockedList.length <= 0">
              <a-empty style="width: 100%;margin-top: 200px;" />
            </template>
          </div>
        </a-spin>
      </div>
    </div>
  </div>
</template>

<script setup>
import { message } from 'ant-design-vue'
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getBlockedJdListApi, unblockJdApi } from '/@/api/index/jd'
import { useUserStore } from '/@/store'
import JdBriefCard from '/@/views/index/components/jd-brief-card.vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const blockedList = ref([])
const fetching = ref(false)

onMounted(() => {
  loadBlocked()
})

const openDetail = (record) => {
  const target = router.resolve({ name: 'jdDetail', query: { id: record.id } })
  window.open(target.href, '_blank')
}

const removeBlock = (record) => {
  unblockJdApi({ username: userStore.user_name, jdId: record.id })
    .then(() => {
      message.success('已取消屏蔽')
      loadBlocked()
    })
    .catch((err) => {
      console.log(err)
    })
}

const loadBlocked = () => {
  fetching.value = true
  getBlockedJdListApi({ username: userStore.user_name })
    .then((res) => {
      blockedList.value = res.data
      fetching.value = false
    })
    .catch((err) => {
      console.log(err.msg)
      fetching.value = false
    })
}
</script>

<style scoped lang="less">
.flex-view {
  display: flex;
}

.blocked-panel {
  flex: 1;

  .header-row {
    display: flex;
    align-items: baseline;
    margin-bottom: 4px;
  }

  .header-title {
    color: #1a3a5c;
    font-weight: 700;
    font-size: 17px;
    letter-spacing: 0.5px;
  }

  .tab-strip {
    position: relative;
    line-height: 42px;
    border-bottom: 1px solid #cedce4;
    height: 12px;
  }
}

.card-flow {
  flex-wrap: wrap;
  gap: 24px;
  justify-content: flex-start;
  margin-top: 24px;

  .card-item {
    position: relative;
    background-color: #f6fbfb;
    min-height: 120px;
    display: block;
    overflow: hidden;
    transition: all .2s linear;
    font-size: 0;
    width: 250px;
    box-sizing: border-box;
    padding: 16px 20px;
    cursor: pointer;

    .unblock-chip {
      position: absolute;
      right: 10px;
      bottom: 10px;
      height: 26px;
      padding: 0 10px;
      border: 1px solid #c5d8f5;
      border-radius: 4px;
      background: #fff;
      color: #4684e2;
      font-size: 12px;
      cursor: pointer;

      &:hover {
        background: #f3f8ff;
      }
    }
  }
}
</style>