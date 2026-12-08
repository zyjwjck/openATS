<template>
  <aside class="profile-sidebar">
    <div class="profile-header">
      <img :src="avatarSource" class="profile-avatar" />
      <div class="profile-identity">
        <h2 class="profile-name">{{ account.user_name }}</h2>
        <span class="profile-activity">活跃1天</span>
      </div>
    </div>

    <div class="profile-stats">
      <template v-if="isRecruiter">
        <div class="stat-cell" @click="goToFavoriteResume">
          <span class="stat-caption">收藏简历</span>
          <strong class="stat-value">{{ favoriteResumeTotal }}</strong>
        </div>
      </template>
      <template v-else>
        <div class="stat-cell" @click="goTo('favoriteJdView')">
          <span class="stat-caption">收藏岗位</span>
          <strong class="stat-value">{{ savedTotal }}</strong>
        </div>
        <div class="stat-separator"></div>
        <div class="stat-cell" @click="goTo('blockJdView')">
          <span class="stat-caption">屏蔽岗位</span>
          <strong class="stat-value">{{ blockedTotal }}</strong>
        </div>
      </template>
    </div>

    <section class="menu-group">
      <h3 class="group-heading">个人设置</h3>
      <button
        v-for="item in settingsMenu"
        :key="item.route"
        type="button"
        class="menu-entry"
        :class="{ 'menu-active': activeRoute === item.route }"
        @click="goTo(item.route)"
      >
        <component v-if="item.iconComponent" :is="item.iconComponent" class="menu-icon" />
        <img v-else :src="item.icon" :alt="item.label" />
        <span>{{ item.label }}</span>
      </button>
    </section>
  </aside>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '/@/store'
import { getFavoriteJdListApi, getBlockedJdListApi } from '/@/api/index/jd'
import { listReceivedResumeApi } from '/@/api/index/submit'
import { listUserCompanyApi } from '/@/api/index/company'

import avatarSource from '/@/assets/images/avatar.jpg'
import settingIcon from '/@/assets/images/setting-icon.svg'
import pushIcon from '/@/assets/images/setting-push-icon.svg'

const account = useUserStore()
const router = useRouter()
const route = useRoute()

const isRecruiter = computed(() => account.jd_role === '1')
const activeRoute = computed(() => route.name as string)

const settingsMenu = computed(() => {
  const base = [
    {
      route: isRecruiter.value ? 'hrUserInfoEditView' : 'userInfoSetting',
      label: '编辑资料',
      icon: settingIcon,
    },
  ]
  // HR 保留推送设置；求职者侧不再提供推送/系统消息
  if (isRecruiter.value) {
    base.push({ route: 'hrPushView', label: '推送设置', icon: pushIcon })
  }
  return base
})

const savedTotal = ref(0)
const blockedTotal = ref(0)
const favoriteResumeTotal = ref(0)

function goTo(name: string) {
  router.push({ name })
}

function goToFavoriteResume() {
  router.push({ name: 'receivedResumeList', query: { favorite: '1' } })
}

async function loadSaved() {
  try {
    const response = await getFavoriteJdListApi({ username: account.user_name })
    savedTotal.value = response.data.length
  } catch (error: any) {
    console.error(error.msg)
  }
}

async function loadBlocked() {
  try {
    const response = await getBlockedJdListApi({ username: account.user_name })
    blockedTotal.value = response.data.length
  } catch (error: any) {
    console.error(error.msg)
  }
}

async function loadFavoriteResume() {
  try {
    const companyRes = await listUserCompanyApi({ userId: account.user_id })
    const company = companyRes.data && companyRes.data[0]
    if (!company) return
    const response = await listReceivedResumeApi({ companyId: company.id, favorite: 1 })
    favoriteResumeTotal.value = (response.data || []).length
  } catch (error: any) {
    console.error(error.msg)
  }
}

onMounted(() => {
  if (isRecruiter.value) {
    loadFavoriteResume()
  } else {
    loadSaved()
    loadBlocked()
  }
})
</script>

<style scoped lang="less">
.profile-sidebar {
  width: 235px;
  flex: none;
  height: fit-content;
  margin-right: 20px;
  overflow: hidden;
  border: 1px solid #eef0f3;
  border-radius: 10px;
  background: #fff;
  box-shadow: 0 2px 12px rgba(20, 40, 80, 0.05);
}

.profile-header {
  display: flex;
  align-items: center;
  padding: 20px 20px 0;
  overflow: hidden;
}

.profile-avatar {
  width: 48px;
  height: 48px;
  margin-right: 14px;
  border: 2px solid #eef4ff;
  border-radius: 50%;
  object-fit: cover;
}

.profile-identity {
  flex: 1;
  overflow: hidden;
}

.profile-name {
  height: 24px;
  margin: 0;
  overflow: hidden;
  color: #152844;
  font-size: 17px;
  font-weight: 600;
  line-height: 24px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-activity {
  display: block;
  height: 16px;
  margin-top: 6px;
  color: #999;
  font-size: 12px;
  line-height: 16px;
}

.profile-stats {
  display: flex;
  align-items: center;
  margin: 12px 20px 20px;
  padding: 12px 0;
  border-radius: 8px;
  background: #f5f7fa;
  text-align: center;
}

.stat-cell {
  flex: 1;
  cursor: pointer;
}

.stat-caption {
  display: block;
  height: 16px;
  color: #999;
  font-size: 12px;
  line-height: 16px;
}

.stat-value {
  display: block;
  height: 22px;
  margin-top: 4px;
  color: #1772f6;
  font-size: 17px;
  font-weight: 700;
  line-height: 22px;
}

.stat-separator {
  width: 1px;
  height: 24px;
  background: #dbe6f5;
}

.menu-group {
  padding: 16px 20px 12px;
  border-top: 1px solid #f2f4f7;

  .group-heading {
    height: 20px;
    margin: 0 0 8px;
    padding-left: 12px;
    color: #8a94a6;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
    line-height: 20px;
  }
}

.menu-entry {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
  height: 42px;
  margin-bottom: 2px;
  padding: 0 12px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  cursor: pointer;
  transition: background 0.2s;

  img,
  .menu-icon {
    width: 20px;
    height: 20px;
    margin-right: 10px;
    opacity: 0.8;
  }

  .menu-icon {
    color: inherit;
    font-size: 18px;
    line-height: 20px;
  }

  span {
    color: #4e5969;
    font-size: 14px;
  }

  &:hover {
    background: #f3f8ff;

    span {
      color: #1772f6;
    }

    img {
      opacity: 1;
    }
  }

  &.menu-active {
    background: #e8f3ff;

    span {
      color: #1772f6;
      font-weight: 600;
    }

    img {
      opacity: 1;
    }

    &::before {
      content: '';
      position: absolute;
      top: 9px;
      bottom: 9px;
      left: 0;
      width: 3px;
      border-radius: 0 3px 3px 0;
      background: #1772f6;
    }
  }
}
</style>
