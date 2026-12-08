<template>
  <div class="job-detail-root">
    <Header />

    <div class="job-detail-body">
      <!-- 岗位头部（风格） -->
      <div class="job-header">
        <div class="jd-head-top">
          <span class="jd-state">正常</span>
          <h1 class="jd-name">{{ detailData.title }}</h1>
          <span class="jd-salary">{{ detailData.salary || '面议' }}</span>
        </div>

        <div class="jd-tags" v-if="detailData.location || detailData.work_expe || detailData.education || detailData.classification_title || detailData.jd_type || (detailData.recruit_type_titles && detailData.recruit_type_titles.length)">
          <span v-if="detailData.location">{{ detailData.location }}</span>
          <span v-if="detailData.work_expe">{{ detailData.work_expe }}</span>
          <span v-if="detailData.education">{{ detailData.education }}</span>
          <span v-if="detailData.jd_type" class="cls jd-type">{{ detailData.jd_type }}</span>
          <span v-if="detailData.classification_title" class="cls">{{ detailData.classification_title }}</span>
          <span v-for="t in (detailData.recruit_type_titles || [])" :key="t" class="cls recruit-type">{{ t }}</span>
        </div>

        <div class="jd-company">
          <div class="company-logo">{{ (detailData.company_title || '?').slice(0, 1) }}</div>
          <div class="company-meta">
            <div class="company-name">{{ detailData.company_title }}</div>
            <div class="company-sub">
              <span v-if="detailData.company_hangye">{{ detailData.company_hangye }}</span>
              <span v-if="detailData.company_guimo">{{ detailData.company_guimo }}</span>
              <span v-if="detailData.company_location">{{ detailData.company_location }}</span>
            </div>
          </div>
        </div>

        <!-- 职位详情：岗位职责 / 任职要求 -->
        <div class="jd-detail" v-if="detailData.responsibilities || detailData.requirements">
          <div class="detail-section" v-if="detailData.responsibilities">
            <div class="section-title">岗位职责</div>
            <p class="section-text">{{ detailData.responsibilities }}</p>
          </div>
          <div class="detail-section" v-if="detailData.requirements">
            <div class="section-title">任职要求</div>
            <p class="section-text">{{ detailData.requirements }}</p>
          </div>
        </div>

        <!-- 操作区：左侧 投递简历+沟通（蓝色按钮），右侧 收藏/分享，最右侧 X 屏蔽该岗位 -->
        <div class="jd-actions">
          <div class="action-left">
            <a-popconfirm title="确定投递?" ok-text="是" cancel-text="否" @confirm="applyForJob(detailData)">
              <button class="primary-btn">
                <img :src="AddIcon" />
                <span>投递简历</span>
              </button>
            </a-popconfirm>
            <button class="primary-btn" @click="launchChat()">
              <img :src="AddIcon" />
              <span>沟通</span>
            </button>
          </div>
          <div class="action-right">
            <button class="ghost-btn" @click="toggleCollect()">
              <img :src="RecommendIcon" />
              <span>收藏 {{ detailData.collect_count }}</span>
            </button>
            <button class="ghost-btn" @click="copyShareLink()">
              <img :src="ShareIcon" />
              <span>分享</span>
            </button>
            <a-popconfirm
              title="确定屏蔽该岗位吗？屏蔽后将不再看到该岗位。"
              ok-text="确定屏蔽"
              cancel-text="取消"
              :ok-button-props="{ danger: true }"
              @confirm="blockThisJob"
            >
              <button class="block-btn" title="屏蔽该岗位">
                <CloseOutlined />
                <span>屏蔽该岗位</span>
              </button>
            </a-popconfirm>
          </div>
        </div>
      </div>

      <!-- 相似岗位（岗位列表风格） -->
      <div class="section-card">
        <div class="block-title" style="margin-bottom: 16px;">相似岗位</div>
        <div class="similar-list">
          <div class="sub-li" v-for="item in recommendData" :key="item.id" @click="openSimilarDetail(item)">
            <div class="jd-main">
              <div class="jd-title-row">
                <span class="jd-name">{{ item.title }}</span>
                <span class="salary">{{ item.salary || '面议' }}</span>
              </div>
              <div class="jd-meta">
                <span v-if="item.location">{{ item.location }}</span>
                <span v-if="item.work_expe">{{ item.work_expe }}</span>
                <span v-if="item.education">{{ item.education }}</span>
                <span v-if="item.classification_title" class="cls">{{ item.classification_title }}</span>
              </div>
            </div>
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
              <button class="apply-btn" @click.stop="openSimilarDetail(item)">查看详情</button>
            </div>
          </div>
          <div v-if="recommendData.length === 0" class="empty-tip">暂无相似岗位</div>
        </div>
      </div>
    </div>

    <!-- 沟通弹窗 -->
    <ChatModal
      v-model:visible="chatVisible"
      :title="'沟通 - ' + (detailData.title || '岗位')"
      :role="chatRole"
      :sender-type="chatSenderType"
      :user-id="userStore.user_id"
      :company-id="detailData.company"
      :jd-id="jdId"
      :my-label="chatMyLabel"
      :other-label="chatOtherLabel"
      :input-placeholder="chatInputPlaceholder"
      :show-invite="chatShowInvite"
      :show-send-resume="chatShowSendResume"
      :send-resume-confirm="chatSendResumeConfirm"
      :invite-label="chatInviteLabel"
    />

    <Footer />
  </div>
</template>
<script setup>
import { message } from "ant-design-vue";
import { CloseOutlined } from "@ant-design/icons-vue";
import { ref, onMounted, computed } from "vue";
import Header from "/@/views/index/components/header.vue";
import Footer from "/@/views/index/components/footer.vue";
import AddIcon from "/@/assets/images/add.svg";
import RecommendIcon from "/@/assets/images/recommend-hover.svg";
import ShareIcon from "/@/assets/images/share-icon.svg";
import {
  detailApi,
  similarJdApi,
} from "/@/api/index/jd";
import { applyJd } from "/@/utils/apply-jd";
import { blockJdApi } from "/@/api/index/jd";
import { addFavoriteUserApi } from "/@/api/index/jd";
import { useRoute, useRouter } from "vue-router/dist/vue-router";
import { useUserStore } from "/@/store";
import ChatModal from "/@/views/index/user/components/chat-modal.vue";

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();

let jdId = ref("");
let detailData = ref({});
let recommendData = ref([]);
let chatVisible = ref(false);

onMounted(() => {
  jdId.value = route.query.id.trim();
  loadJobDetail();
  loadSimilarJobs();
});

const loadJobDetail = () => {
  detailApi({ id: jdId.value })
    .then((res) => {
      detailData.value = res.data;
    })
    .catch((err) => {
      message.error("获取详情失败");
    });
};
const blockThisJob = () => {
  if (!userStore.user_id) {
    message.warn("请先登录");
    router.push({ name: "login" });
    return;
  }
  blockJdApi({ jdId: jdId.value, username: userStore.user_name })
    .then((res) => {
      message.success("已屏蔽该岗位");
      loadJobDetail();
    })
    .catch((err) => {
      console.log("屏蔽失败", err);
    });
};
const toggleCollect = () => {
  if (!userStore.user_id) {
    message.warn("请先登录");
    router.push({ name: "login" });
    return;
  }
  addFavoriteUserApi({ jdId: jdId.value, username: userStore.user_name })
    .then((res) => {
      message.success(res.msg);
      loadJobDetail();
    })
    .catch((err) => {
      console.log("收藏失败");
    });
};
const copyShareLink = () => {
  const content = "分享一个非常好玩的网站 " + window.location.href;
  const weiboUrl = "http://service.weibo.com/share/share.php?title=" + content;
  window.open(weiboUrl);
};
const applyForJob = (detailData) => {
  applyJd(detailData);
};
const loadSimilarJobs = () => {
  similarJdApi({ id: jdId.value }).then((res) => {
    recommendData.value = res.data || [];
  }).catch(() => {
    recommendData.value = [];
  });
};
const openSimilarDetail = (item) => {
  let text = router.resolve({ name: "jdDetail", query: { id: item.id } });
  window.open(text.href, "_blank");
};

const ensureLogin = () => {
  if (!userStore.user_id) {
    message.warn("请先登录");
    router.push({ name: "login" });
    return false;
  }
  return true;
};

const isHrRole = computed(() => String(userStore.jd_role) === '2')

const chatRole = computed(() => isHrRole.value ? 'hr' : 'jobseeker')
const chatSenderType = computed(() => isHrRole.value ? '1' : '0')
const chatMyLabel = computed(() => isHrRole.value ? '我(HR)' : '我')
const chatOtherLabel = computed(() => isHrRole.value ? '求职者' : 'HR')
const chatInputPlaceholder = computed(() => isHrRole.value ? '输入消息，回复求职者...' : '输入消息，与HR沟通...')
const chatShowInvite = computed(() => isHrRole.value)
const chatShowSendResume = computed(() => !isHrRole.value)
const chatSendResumeConfirm = computed(() => '确定发送简历?')
const chatInviteLabel = computed(() => isHrRole.value ? '已邀请发送简历' : 'HR 邀请您发送简历')

const launchChat = () => {
  if (!ensureLogin()) return;
  chatVisible.value = true;
};
</script>
<style scoped lang="less">
.job-detail-root {
  background: #f5f7fa;
  min-height: 100vh;
}

.job-detail-body {
  max-width: 1100px;
  margin: 89px auto 40px;
  padding: 0 12px;
}

/* 岗位头部卡片 */
.job-header {
  background: #fff;
  border-radius: 10px;
  padding: 24px 28px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(20, 40, 80, 0.05);

  .jd-head-top {
    display: flex;
    align-items: baseline;
    gap: 14px;
    flex-wrap: wrap;

    .jd-state {
      font-weight: 500;
      color: #4684e2;
      background: rgba(70, 132, 226, 0.1);
      border-radius: 4px;
      padding: 4px 10px;
      font-size: 13px;
    }
    .jd-name {
      font-size: 26px;
      font-weight: 700;
      color: #152844;
      margin: 0;
    }
    .jd-salary {
      font-size: 24px;
      font-weight: 700;
      color: #fe574a;
    }
  }

  .jd-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 16px;
    margin: 14px 0;
    font-size: 14px;
    color: #666;

    .cls {
      color: #4684e2;
      background: #eef4ff;
      padding: 1px 8px;
      border-radius: 4px;
    }
  }

  .jd-company {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
    border-top: 1px solid #f2f4f7;
    border-bottom: 1px solid #f2f4f7;

    .company-logo {
      width: 44px;
      height: 44px;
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
    .company-meta {
      .company-name {
        font-size: 15px;
        font-weight: 500;
        color: #333;
      }
      .company-sub {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 13px;
        color: #999;
        margin-top: 2px;
      }
    }
  }

  .jd-desc {
    margin: 16px 0 20px;
    font-size: 15px;
    line-height: 26px;
    color: #484848;
    white-space: pre-wrap;
  }

  .jd-actions {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;

    .action-left,
    .action-right {
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }

    button {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      height: 40px;
      padding: 0 18px;
      border-radius: 6px;
      font-size: 14px;
      cursor: pointer;
      transition: all 0.2s;
      border: 1px solid transparent;

      img {
        width: 16px;
        height: 16px;
      }
    }

    .primary-btn {
      background: #4684e2;
      color: #fff;
      border-color: #4684e2;

      &:hover {
        background: #3a72c9;
      }
    }
    .ghost-btn {
      background: #fff;
      color: #4684e2;
      border-color: #c5d8f5;

      &:hover {
        background: #f3f8ff;
      }
    }
    .block-btn {
      background: #fff;
      color: #ff4d4f;
      border-color: #ffa39e;

      &:hover {
        background: #fff1f0;
      }
    }
  }
}

/* 通用区块卡片 */
.section-card {
  background: #fff;
  border-radius: 10px;
  padding: 20px 28px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(20, 40, 80, 0.05);

  .block-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .block-title {
    font-size: 18px;
    font-weight: 600;
    color: #152844;
  }
  .link-btn {
    background: none;
    border: 0;
    color: #4684e2;
    font-size: 14px;
    cursor: pointer;
  }
}

.comment-preview {
  margin-top: 12px;
  .cp-item {
    display: flex;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px dashed #eef0f3;
    .cp-name {
      color: #152844;
      font-weight: 600;
      font-size: 14px;
      flex: none;
    }
    .cp-content {
      color: #666;
      font-size: 14px;
    }
  }
}

.empty-tip {
  padding: 24px 0;
  text-align: center;
  color: #999;
  font-size: 14px;
}

/* 热门推荐：岗位列表风格（与 /zhaopin/jdList 一致） */
.similar-list {
  display: flex;
  flex-direction: column;

  .sub-li {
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
      width: 320px;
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
    }
  }
}

/* 弹窗内评论 */
.publish {
  align-items: center;
  margin-bottom: 8px;

  .mine-img {
    flex: none;
    width: 40px;
    height: 40px;
    margin-right: 12px;
    border-radius: 50%;
  }
  .content-input {
    flex: 1;
    background: #f6f9fb;
    border-radius: 4px;
    height: 36px;
    line-height: 36px;
    color: #484848;
    padding: 5px 12px;
    outline: none;
    border: 0;
  }
  .send-btn {
    background: #4684e2;
    border-radius: 4px;
    flex: none;
    margin-left: 10px;
    width: 80px;
    height: 36px;
    line-height: 36px;
    font-size: 14px;
    color: #fff;
    outline: none;
    border: 0;
    cursor: pointer;
  }
}

.tab-view {
  justify-content: space-between;
  font-size: 14px;
  align-items: center;
  margin: 16px 0;

  .count-text {
    color: #484848;
  }
  .tab-box {
    color: #5f77a6;
    align-items: center;

    .tab-select {
      color: #152844;
    }
    span {
      cursor: pointer;
    }
    .line {
      height: 12px;
      width: 1px;
      margin: 0 12px;
      background: #cedce4;
    }
  }
}

.comments-list {
  max-height: 420px;
  overflow-y: auto;

  .comment-item {
    .flex-item {
      align-items: center;
      padding-top: 16px;

      .avator {
        flex: none;
        width: 40px;
        height: 40px;
        margin-right: 12px;
        border-radius: 50%;
      }
      .person {
        flex: 1;
        .name {
          color: #152844;
          font-weight: 600;
          font-size: 14px;
          height: 22px;
        }
        .time {
          color: #5f77a6;
          font-size: 12px;
          height: 16px;
          margin-top: 2px;
        }
      }
      .float-right {
        color: #4684e2;
        font-size: 14px;
        span {
          margin-left: 8px;
          cursor: pointer;
        }
        .num {
          color: #152844;
          margin-left: 6px;
          cursor: auto;
        }
      }
    }
  }
}

.comment-content {
  margin-top: 8px;
  color: #484848;
  font-size: 14px;
  line-height: 22px;
  padding-bottom: 16px;
  border-bottom: 1px dashed #cedce4;
  margin-left: 52px;
  overflow: hidden;
  word-break: break-word;
}

.flex-view {
  display: flex;
}

.detail-section {
  margin-bottom: 18px;
  .section-title {
    font-size: 15px;
    font-weight: 600;
    color: #152844;
    margin-bottom: 8px;
    padding-left: 10px;
    border-left: 3px solid #4684e2;
  }
  .section-text {
    margin: 0;
    font-size: 14px;
    line-height: 24px;
    color: #484848;
    white-space: pre-wrap;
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

.jd-detail {
  margin-top: 16px;
}

</style>
