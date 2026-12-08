<template>
  <PageCard>
    <PageHeader title="我的简历">
      <!-- AI 简历质量评估入口（折叠在标题栏右侧） -->
      <div class="quality-entry">
        <button
          type="button"
          class="quality-trigger"
          :class="{ 'quality-trigger-open': qualityExpanded }"
          :disabled="evaluating"
          @click="onQualityEntryClick"
        >
          <span v-if="evaluating" class="quality-trigger-text">评估中…</span>
          <span v-else-if="qualityResult && qualityResult.status !== 'failed'" class="quality-trigger-text">
            简历质量：<b :class="'ql-' + qualityResult.level">{{ qualityResult.level }}</b>
          </span>
          <span v-else class="quality-trigger-text">AI 评估简历质量</span>
          <span class="quality-caret" :class="{ open: qualityExpanded }"></span>
        </button>
        <!-- 折叠内容：评估结果详情 -->
        <div v-show="qualityExpanded" class="quality-card">
          <div v-if="qualityLoading" class="quality-tip">正在加载评估结果…</div>
          <div v-else-if="evaluating" class="quality-tip">{{ evalTip }}</div>
          <div v-else-if="!qualityResult" class="quality-tip">保存简历后将自动进行质量评估。</div>
          <div v-else-if="qualityResult.status === 'failed'" class="quality-tip quality-error">
            评估失败：{{ qualityResult.error_msg || '请稍后重试' }}
          </div>
          <template v-else>
            <div class="quality-overview">
              <div class="level-box" :class="'level-' + qualityResult.level">
                <div class="level-value">{{ qualityResult.level }}</div>
                <div class="level-label">综合 {{ Number(qualityResult.overall_score).toFixed(1) }} / 5</div>
              </div>
              <div class="dimension-bars">
                <div v-for="d in qualityDimensions" :key="d.key" class="dimension-row">
                  <span class="dimension-name">{{ d.label }}</span>
                  <div class="dimension-track">
                    <div class="dimension-fill" :style="{ width: (d.score / 5 * 100) + '%' }"></div>
                  </div>
                  <span class="dimension-score">{{ d.score }}</span>
                </div>
              </div>
            </div>
            <div v-if="qualityResult.overall_summary" class="quality-summary">
              {{ qualityResult.overall_summary }}
            </div>
            <div v-if="qualityResult.suggestions && qualityResult.suggestions.length" class="quality-suggestions">
              <div class="suggest-title">优化建议</div>
              <ol>
                <li v-for="(s, i) in qualityResult.suggestions" :key="i">{{ s }}</li>
              </ol>
            </div>
            <div class="quality-footer">
              <a-button size="small" type="link" :loading="evaluating" @click="reevaluate()">重新评估</a-button>
            </div>
          </template>
        </div>
      </div>
    </PageHeader>

    <a-spin :spinning="loading" style="min-height: 200px;">
      <div class="list-content">
        <div class="edit-view">
          <!-- 头像：整行 -->
          <div class="item flex-view full-row">
            <div class="label">头像</div>
            <div class="right-box avatar-box flex-view">
              <img v-if="tData.form && tData.form.avatar" :src="tData.form.avatar" class="avatar">
              <img v-else :src="AvatarIcon" class="avatar">
              <div class="change-tips flex-view">
                <a-upload
                  name="file"
                  accept="image/*"
                  :multiple="false"
                  :show-upload-list="false"
                  :before-upload="beforeUpload"
                >
                  <label>点击更换头像</label>
                </a-upload>
                <a-button v-if="tData.form && tData.form.avatar" type="link" size="small" class="avatar-remove" @click="removeAvatar">删除头像</a-button>
                <p class="tip">图片格式支持 GIF、PNG、JPEG，尺寸不小于 200 PX，小于 4 MB</p>
              </div>
            </div>
          </div>

          <!-- 姓名 / 性别：一行两个 -->
          <div class="item flex-view">
            <div class="label">姓名</div>
            <div class="right-box">
              <input type="text" v-model="tData.form.name" placeholder="请输入姓名" maxlength="20" class="input-dom">
              <p class="tip">支持中英文，长度不能超过 20 个字符</p>
            </div>
          </div>
          <div class="item flex-view">
            <div class="label">性别</div>
            <div class="right-box">
              <a-select
                v-model:value="tData.form.sex"
                :options="sexOptions"
                placeholder="请选择性别"
                allow-clear
                class="form-control"
              />
            </div>
          </div>

          <!-- 手机号 / 邮箱：紧接姓名、性别下方 -->
          <div class="item flex-view">
            <div class="label">手机号</div>
            <div class="right-box">
              <input type="text" v-model="tData.form.mobile" placeholder="请输入手机号" maxlength="100" class="input-dom">
            </div>
          </div>
          <div class="item flex-view">
            <div class="label">邮箱</div>
            <div class="right-box">
              <input type="text" v-model="tData.form.email" placeholder="请输入邮箱" maxlength="100" class="input-dom">
            </div>
          </div>

          <!-- 求职意向地 / 期望薪酬：一行两个 -->
          <div class="item flex-view">
            <div class="label">求职意向地</div>
            <div class="right-box">
              <a-cascader
                v-model:value="intentionCity"
                :options="regionOptions"
                :show-search="{ filter: regionFilter }"
                placeholder="按省 / 市选择"
                change-on-select
                allow-clear
                class="form-control"
              />
            </div>
          </div>
          <div class="item flex-view">
            <div class="label">期望薪酬</div>
            <div class="right-box">
              <a-input v-model:value="tData.form.expect_salary" placeholder="如 20 或 20-30" class="form-control">
                <template #addonAfter>K/月</template>
              </a-input>
            </div>
          </div>

          <!-- 期望岗位 / 求职状态：一行两个 -->
          <div class="item flex-view">
            <div class="label">期望岗位</div>
            <div class="right-box">
              <a-select
                v-model:value="expectJdLabels"
                mode="tags"
                :token-separators="[',', '，']"
                placeholder="输入岗位后回车，或用中英文逗号分隔"
                class="form-control"
              />
              <p class="tip">可填多个，支持中英文逗号，如：Java开发，产品经理, 数据分析师</p>
            </div>
          </div>
          <div class="item flex-view">
            <div class="label">求职状态</div>
            <div class="right-box">
              <a-select
                v-model:value="tData.form.job_status"
                :options="jobStatusOptions"
                placeholder="请选择求职状态"
                allow-clear
                class="form-control"
              />
            </div>
          </div>

          <!-- 教育经历：整行，支持多段 -->
          <div class="item flex-view full-row exp-section">
            <div class="exp-toolbar">
              <div class="label">教育经历</div>
              <a-button type="link" class="exp-add" @click="addEducation">+ 添加一段</a-button>
            </div>
            <div class="right-box">
              <div class="exp-card" v-for="(edu, i) in tData.form.educations" :key="'edu' + i">
                <div class="exp-card-head">
                  <span class="exp-index">第 {{ i + 1 }} 段</span>
                  <a-tag v-if="edu.is_highest" color="blue" class="highest-tag">最高学历</a-tag>
                  <a-button type="link" danger size="small" @click="removeEducation(i)">删除本段</a-button>
                </div>
                <div class="exp-grid">
                  <div class="exp-field">
                    <span class="ef-label">学校</span>
                    <input v-model="edu.school" placeholder="请输入学校" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field">
                    <span class="ef-label">专业</span>
                    <input v-model="edu.major" placeholder="请输入专业" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field">
                    <span class="ef-label">学历</span>
                    <a-select v-model:value="edu.degree" :options="educationOptions" placeholder="请选择学历" allow-clear class="form-control" />
                  </div>
                  <div class="exp-field">
                    <span class="ef-label">是否全日制</span>
                    <a-select v-model:value="edu.full_time" placeholder="请选择" allow-clear class="form-control">
                      <a-select-option value="是">是</a-select-option>
                      <a-select-option value="否">否</a-select-option>
                    </a-select>
                  </div>                  
                  <div class="exp-field exp-field-full">
                    <span class="ef-label">起止时间</span>
                    <div class="exp-range">
                      <a-date-picker
                        :value="toMonthValue(edu.start)"
                        @change="(val) => onMonthChange(edu, 'start', val)"
                        picker="month" format="YYYY-MM" placeholder="开始"
                        size="large" class="form-control"
                      />
                      <span class="exp-sep">~</span>
                      <a-date-picker
                        :value="toMonthValue(edu.end)"
                        @change="(val) => onMonthChange(edu, 'end', val)"
                        picker="month" format="YYYY-MM" placeholder="结束"
                        size="large" class="form-control"
                      />
                    </div>
                  </div>


                  <div class="exp-field exp-field-full exp-field-highest" v-if="tData.form.educations.length > 1">
                    <span class="ef-label">是否最高学历</span>
                    <a-radio-group :value="edu.is_highest ? '是' : '否'" @change="(val) => onHighestChange(i, val)">
                      <a-radio value="是">是</a-radio>
                      <a-radio value="否">否</a-radio>
                    </a-radio-group>
                  </div>
                </div>
              </div>
              <div v-if="!tData.form.educations.length" class="exp-empty">暂无教育经历，点击右上角「+ 添加一段」</div>
            </div>
          </div>

          <!-- 工作经历：整行，支持多段 -->
          <div class="item flex-view full-row exp-section">
            <div class="exp-toolbar">
              <div class="label">工作经历</div>
              <a-button type="link" class="exp-add" @click="addWork">+ 添加一段</a-button>
            </div>
            <div class="right-box">
              <div class="exp-card" v-for="(w, i) in tData.form.works" :key="'w' + i">
                <div class="exp-card-head">
                  <span class="exp-index">第 {{ i + 1 }} 段</span>
                  <a-button type="link" danger size="small" @click="removeWork(i)">删除本段</a-button>
                </div>
                <div class="exp-grid">
                  <div class="exp-field">
                    <span class="ef-label">公司</span>
                    <input v-model="w.company" placeholder="请输入公司" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field">
                    <span class="ef-label">职位</span>
                    <input v-model="w.title" placeholder="请输入职位" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field exp-field-full">
                    <span class="ef-label">起止时间</span>
                    <div class="exp-range">
                      <a-date-picker
                        :value="toMonthValue(w.start)"
                        @change="(val) => onMonthChange(w, 'start', val)"
                        picker="month" format="YYYY-MM" placeholder="开始"
                        size="large" class="form-control"
                      />
                      <span class="exp-sep">~</span>
                      <a-date-picker
                        :value="toMonthValue(w.end)"
                        @change="(val) => onMonthChange(w, 'end', val)"
                        picker="month" format="YYYY-MM" placeholder="结束"
                        size="large" class="form-control"
                      />
                    </div>
                  </div>
                  <div class="exp-field exp-field-full">
                    <span class="ef-label">工作描述</span>
                    <a-textarea v-model:value="w.desc" placeholder="请输入工作描述" :rows="3" class="form-control" />
                  </div>
                </div>
              </div>
              <div v-if="!tData.form.works.length" class="exp-empty">暂无工作经历，点击右上角「+ 添加一段」</div>
            </div>
          </div>

          <!-- 项目经历：整行，支持多段 -->
          <div class="item flex-view full-row exp-section">
            <div class="exp-toolbar">
              <div class="label">项目经历</div>
              <a-button type="link" class="exp-add" @click="addProject">+ 添加一段</a-button>
            </div>
            <div class="right-box">
              <div class="exp-card" v-for="(p, i) in tData.form.projects" :key="'p' + i">
                <div class="exp-card-head">
                  <span class="exp-index">第 {{ i + 1 }} 段</span>
                  <a-button type="link" danger size="small" @click="removeProject(i)">删除本段</a-button>
                </div>
                <div class="exp-grid exp-grid-3">
                  <div class="exp-field">
                    <span class="ef-label">项目名称</span>
                    <input v-model="p.name" placeholder="请输入项目名称" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field">
                    <span class="ef-label">担任角色</span>
                    <input v-model="p.role" placeholder="请输入角色" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field">
                    <span class="ef-label">所属企业</span>
                    <input v-model="p.company" placeholder="请输入所属企业" maxlength="100" class="input-dom">
                  </div>
                  <div class="exp-field exp-field-full">
                    <span class="ef-label">起止时间</span>
                    <div class="exp-range">
                      <a-date-picker
                        :value="toMonthValue(p.start)"
                        @change="(val) => onMonthChange(p, 'start', val)"
                        picker="month" format="YYYY-MM" placeholder="开始"
                        size="large" class="form-control"
                      />
                      <span class="exp-sep">~</span>
                      <a-date-picker
                        :value="toMonthValue(p.end)"
                        @change="(val) => onMonthChange(p, 'end', val)"
                        picker="month" format="YYYY-MM" placeholder="结束"
                        size="large" class="form-control"
                      />
                    </div>
                  </div>
                  <div class="exp-field exp-field-full">
                    <span class="ef-label">项目描述</span>
                    <a-textarea v-model:value="p.desc" placeholder="请输入项目描述" :rows="3" class="form-control" />
                  </div>
                </div>
              </div>
              <div v-if="!tData.form.projects.length" class="exp-empty">暂无项目经历，点击右上角「+ 添加一段」</div>
            </div>
          </div>

          <!-- 简历附件：整行 -->
          <div class="item flex-view full-row">
            <div class="label">简历附件</div>
            <div class="right-box upload-box">
              <a-upload
                name="file1"
                :multiple="false"
                :before-upload="beforeUpload1"
              >
                <a-button>
                  <UploadOutlined />
                  点击选择文件
                </a-button>
              </a-upload>
              <span class="tip file-tip">（docx或pdf）</span>
              <a v-if="tData.form.raw" :href="tData.form.downloadUrl" class="download-link">下载</a>
            </div>
          </div>

          <button class="save" @click="submit()">保存</button>
        </div>
      </div>
    </a-spin>
  </PageCard>
</template>

<script setup>
import {message} from "ant-design-vue";
import {UploadOutlined} from '@ant-design/icons-vue';
import dayjs from 'dayjs';
import {
  detailApi, createApi, updateApi, qualityResultApi, reevaluateApi
} from '/@/api/index/resume'
import { updateUserInfoApi } from '/@/api/index/user'
import {regionOptions, formatRegion, parseRegion} from '/@/utils/region'
import {BASE_URL} from "/@/store/constants";
import {useUserStore} from "/@/store";
import AvatarIcon from '/@/assets/images/avatar.jpg'
import PageHeader from '/@/views/index/components/page-header.vue'
import PageCard from '/@/views/index/components/page-card.vue'

const router = useRouter();
const userStore = useUserStore();

const sexOptions = [
  {label: '男', value: '男'},
  {label: '女', value: '女'},
]
const jobStatusOptions = [
  {label: '在职看机会', value: '在职看机会'},
  {label: '在职可快速到岗', value: '在职可快速到岗'},
  {label: '已离职', value: '已离职'},
]
const educationOptions = [
  {label: '不限', value: '不限'},
  {label: '高中及以下', value: '高中及以下'},
  {label: '大专', value: '大专'},
  {label: '本科', value: '本科'},
  {label: '硕士', value: '硕士'},
  {label: '博士', value: '博士'},
]

const regionFilter = (inputValue, path) =>
  path.some(option => option.label.toLowerCase().indexOf(inputValue.toLowerCase()) > -1)

let loading = ref(false)
// ---- STAR 简历质量评估状态 ----
let qualityResult = ref(null)
let qualityLoading = ref(false)
let qualityExpanded = ref(false)
let evaluating = ref(false)
let evalTip = ref('正在按 STAR 原则评估，请稍候…')
let evalPollTimer = null
let evalPollCount = 0
let evalPollTicks = 0
const evalTips = [
  '正在通读你的工作与项目经历…',
  '正在按 STAR 原则分析情境与任务…',
  '正在评估行动描述与个人贡献…',
  '正在核对成果量化情况…',
  '正在整理优化建议，马上就好…',
]
const qualityDimensions = computed(() => {
  const r = qualityResult.value
  if (!r) return []
  return [
    {key: 'situation', label: '情境 S', score: r.situation_score || 0},
    {key: 'task', label: '任务 T', score: r.task_score || 0},
    {key: 'action', label: '行动 A', score: r.action_score || 0},
    {key: 'result', label: '结果 R', score: r.result_score || 0},
  ]
})

let tData = reactive({
  form: {
    id: undefined,
    name: undefined,
    sex: undefined,
    birthday: undefined,
    education: undefined,
    school: undefined,
    avatar: undefined,
    avatarFile: undefined,
    rawFile: undefined,
    raw: undefined,
    email: undefined,
    mobile: undefined,
    description: undefined,
    downloadUrl: undefined,
    intention_city: '',
    expect_salary: '',
    expect_jd: '',
    job_status: '',
    educations: [],
    works: [],
    projects: [],
  }
})

// 级联选择值为数组，落库为「省 / 市」字符串
const intentionCity = computed({
  get: () => parseRegion(tData.form.intention_city),
  set: (val) => { tData.form.intention_city = formatRegion(val) }
})

// 期望岗位：标签数组 <-> 逗号分隔字符串，兼容中英文逗号
const expectJdLabels = computed({
  get: () => (tData.form.expect_jd || '').split(/[,，]/).map(s => s.trim()).filter(Boolean),
  set: (val) => {
    const list = (val || [])
      .flatMap(s => String(s).split(/[,，]/))
      .map(s => s.trim())
      .filter(Boolean)
    tData.form.expect_jd = Array.from(new Set(list)).join(',')
  }
})

onMounted(() => {
  getDetail()
  loadQuality()
})

watch(() => userStore.user_id, (id) => {
  if (id) {
    getDetail()
    loadQuality()
  }
})

// 起止时间：库里存 YYYY-MM 字符串，DatePicker 用 dayjs 对象，这里做双向转换
const toMonthValue = (val) => {
  if (!val) return undefined
  const d = dayjs(val)
  return d.isValid() ? d : undefined
}
const onMonthChange = (row, key, val) => {
  row[key] = val ? val.format('YYYY-MM') : ''
}

// 三段经历的增删（每段为多段结构）
const emptyEducation = () => ({ school: '', major: '', degree: undefined, full_time: '是', start: '', end: '', is_highest: false })
const emptyWork = () => ({ company: '', title: '', start: '', end: '', desc: '' })
const emptyProject = () => ({ name: '', role: '', company: '', start: '', end: '', desc: '' })

const setHighestEducation = (index) => {
  tData.form.educations.forEach((edu, i) => { edu.is_highest = i === index })
}
const onHighestChange = (index, val) => {
  if (val === '是') setHighestEducation(index)
}
const addEducation = () => tData.form.educations.push(emptyEducation())
const removeEducation = (i) => {
  const removed = tData.form.educations.splice(i, 1)[0]
  if (removed?.is_highest && tData.form.educations.length) {
    tData.form.educations[0].is_highest = true
  }
}
const addWork = () => tData.form.works.push(emptyWork())
const removeWork = (i) => tData.form.works.splice(i, 1)
const addProject = () => tData.form.projects.push(emptyProject())
const removeProject = (i) => tData.form.projects.splice(i, 1)

let avatarObjectUrl = ''
let avatarRemoved = false

const beforeUpload = (file) => {
  if (avatarObjectUrl) URL.revokeObjectURL(avatarObjectUrl)
  const fileName = new Date().getTime().toString() + '.' + file.type.substring(6)
  const copyFile = new File([file], fileName)
  tData.form.avatarFile = copyFile
  avatarObjectUrl = URL.createObjectURL(file)
  tData.form.avatar = avatarObjectUrl
  avatarRemoved = false
  return false
}

const removeAvatar = () => {
  if (avatarObjectUrl) {
    URL.revokeObjectURL(avatarObjectUrl)
    avatarObjectUrl = ''
  }
  tData.form.avatar = ''
  tData.form.avatarFile = undefined
  avatarRemoved = true
}

onBeforeUnmount(() => {
  if (avatarObjectUrl) URL.revokeObjectURL(avatarObjectUrl)
})

const beforeUpload1 = (file) => {
  const fileName = new Date().getTime().toString() + '.' + file.type.substring(6)
  const copyFile = new File([file], fileName)
  tData.form.rawFile = copyFile
  return false
}

// ---- STAR 简历质量评估逻辑 ----
// 统计简历文本字数（用于评估前校验，避免空泛简历浪费评估）
const getResumeTextLength = () => {
  const f = tData.form || {}
  const parts = [
    f.name, f.education, f.school, f.expect_jd, f.description
  ]
  ;(f.educations || []).forEach(e => {
    parts.push(e.school, e.major, e.degree)
  })
  ;(f.works || []).forEach(w => {
    parts.push(w.company, w.title, w.desc)
  })
  ;(f.projects || []).forEach(p => {
    parts.push(p.name, p.role, p.company, p.desc)
  })
  return parts.filter(Boolean).join('').replace(/\s/g, '').length
}
const MIN_RESUME_LENGTH = 200

// 标题栏评估入口：有结果则展开/收起；无结果则触发评估
const onQualityEntryClick = () => {
  if (evaluating.value) return
  if (qualityResult.value && qualityResult.value.status !== 'failed') {
    qualityExpanded.value = !qualityExpanded.value
    return
  }
  // 尚未评估：校验字数后触发
  if (getResumeTextLength() < MIN_RESUME_LENGTH) {
    message.warning(`请完善简历（不少于 ${MIN_RESUME_LENGTH} 字）后再评估`)
    return
  }
  reevaluate()
}

const loadQuality = () => {
  if (!userStore.user_id) {
    qualityResult.value = null
    qualityLoading.value = false
    return
  }
  qualityLoading.value = true
  qualityResultApi({user: userStore.user_id}).then(res => {
    qualityResult.value = res.data || null
    qualityLoading.value = false
  }).catch(err => {
    console.log(err)
    qualityLoading.value = false
  })
}

const stopPolling = () => {
  if (evalPollTimer) {
    clearTimeout(evalPollTimer)
    evalPollTimer = null
  }
}

const pollQuality = () => {
  stopPolling()
  evalPollCount = 0
  evalPollTicks = 0
  evaluating.value = true
  const tick = () => {
    evalPollTicks += 1
    if (evalPollCount < evalTips.length) {
      evalTip.value = evalTips[evalPollCount]
      evalPollCount++
    }
    qualityResultApi({user: userStore.user_id}).then(res => {
      const data = res.data
      if (data) {
        qualityResult.value = data
        evaluating.value = false
        if (data.status === 'failed') {
          message.warning('评估未成功，请稍后重试')
        } else {
          message.success('简历质量评估已完成')
        }
        return
      }
      // 大模型评估较慢，最多轮询约 90 秒
      if (evalPollTicks > 45) {
        evaluating.value = false
        message.info('评估仍在生成中，稍后刷新页面查看')
        return
      }
      evalPollTimer = setTimeout(tick, 2000)
    }).catch(err => {
      console.log(err)
      evaluating.value = false
    })
  }
  evalPollTimer = setTimeout(tick, 1000)
}

const reevaluate = () => {
  if (getResumeTextLength() < MIN_RESUME_LENGTH) {
    message.warning(`请完善简历（不少于 ${MIN_RESUME_LENGTH} 字）后再评估`)
    return
  }
  evaluating.value = true
  qualityExpanded.value = true
  evalTip.value = '正在按 STAR 原则重新评估，请稍候…'
  reevaluateApi({user: userStore.user_id}).then(res => {
    if (res.code !== 0) {
      evaluating.value = false
      message.error(res.msg || '触发评估失败')
      return
    }
    pollQuality()
  }).catch(err => {
    console.log(err)
    evaluating.value = false
  })
}

const getDetail = () => {
  loading.value = true
  let userId = userStore.user_id
  detailApi({user: userId}).then(res => {
    tData.form = res.data
    avatarRemoved = false
    if (tData.form.avatar) {
      tData.form.avatar = BASE_URL + tData.form.avatar
    }
    if (tData.form.raw) {
      tData.form.downloadUrl = BASE_URL + tData.form.raw
    }
    // 经历字段归一化为数组，避免 null / 非数组导致渲染报错
    ;['educations', 'works', 'projects'].forEach(k => {
      if (!Array.isArray(tData.form[k])) tData.form[k] = []
    })
    // 旧数据补默认全日制，保证下拉框不会空白
    tData.form.educations.forEach(edu => {
      if (edu.full_time !== '是' && edu.full_time !== '否') edu.full_time = '是'
    })
    // 最高学历标注：单段默认最高；多段沿用已标注，没有标注时默认第一段
    const edus = tData.form.educations
    if (edus.length && !edus.some(e => e.is_highest)) {
      edus[0].is_highest = true
    } else if (edus.length > 1) {
      const highest = edus.filter(e => e.is_highest)
      if (highest.length > 1) highest.slice(1).forEach(e => { e.is_highest = false })
    }
    loading.value = false
  }).catch(err => {
    console.log(err)
    loading.value = false
  })
}

const submit = async () => {
  // 最高学历/学校由教育经历中标注的那段同步，避免在两处重复编辑
  const highestEdu = tData.form.educations.find(e => e.is_highest) || tData.form.educations[0]
  if (highestEdu) {
    tData.form.education = highestEdu.degree || ''
    tData.form.school = highestEdu.school || ''
  }

  let formData = new FormData()
  let userId = userStore.user_id
  formData.append('user', userId)
  if (tData.form.rawFile) {
    formData.append('raw', tData.form.rawFile)
  }
  // 始终提交文本字段（含空值），保证字段可被清空
  const textFields = [
    'name', 'sex', 'email', 'mobile', 'education', 'school',
    'intention_city', 'expect_salary', 'expect_jd', 'job_status'
  ]
  textFields.forEach(key => {
    formData.append(key, tData.form[key] === undefined || tData.form[key] === null ? '' : tData.form[key])
  })
  // 三段经历以 JSON 字符串提交（multipart 无法传数组，后端解析后存入 JSON 列）
  const jsonFields = ['educations', 'works', 'projects']
  jsonFields.forEach(key => {
    const list = tData.form[key] || []
    const normalized = key === 'educations'
      ? list.map(edu => ({ ...edu, full_time: edu.full_time === '否' ? '否' : '是' }))
      : list
    formData.append(key, JSON.stringify(normalized))
  })

  const afterSaved = () => {
    qualityExpanded.value = true
    getDetail()
    if (getResumeTextLength() < MIN_RESUME_LENGTH) {
      message.info(`简历已保存；内容不足 ${MIN_RESUME_LENGTH} 字，完善后可进行 AI 质量评估`)
      return
    }
    message.success('保存成功，正在评估简历质量…')
    pollQuality()
  }
  try {
    // 头像属于用户资料，HR 端也从 user.avatar 读取，单独走用户更新接口落库
    if (avatarRemoved) {
      const clearForm = new FormData()
      clearForm.append('clear_avatar', '1')
      await updateUserInfoApi({id: userId}, clearForm)
    } else if (tData.form.avatarFile) {
      const avatarForm = new FormData()
      avatarForm.append('avatar', tData.form.avatarFile)
      await updateUserInfoApi({id: userId}, avatarForm)
    }
    if (tData.form.id) {
      await updateApi({id: tData.form.id}, formData)
    } else {
      await createApi(formData)
    }
    afterSaved()
  } catch (err) {
    console.log(err)
  }
}
</script>

<style scoped lang="less">
/* 仅针对原生 .input-dom 做样式，避免误伤 Ant 组件内部的 input/textarea */
input.input-dom, textarea.intro {
  outline: none;
}

/* ---- STAR 简历质量评估入口（折叠在标题栏右侧） ---- */
.quality-entry {
  position: relative;
}
.quality-trigger {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid #adc6ff;
  background: #f0f5ff;
  color: #2f54eb;
  border-radius: 16px;
  padding: 3px 12px;
  font-size: 13px;
  line-height: 20px;
  cursor: pointer;
  transition: all .2s;
}
.quality-trigger:hover { background: #e6efff; }
.quality-trigger:disabled { opacity: .6; cursor: default; }
.quality-trigger-text b { font-weight: 700; }
.quality-trigger-text .ql-高 { color: #52c41a; }
.quality-trigger-text .ql-中 { color: #faad14; }
.quality-trigger-text .ql-低 { color: #ff4d4f; }
.quality-caret {
  display: inline-block;
  width: 0;
  height: 0;
  border-left: 4px solid transparent;
  border-right: 4px solid transparent;
  border-top: 5px solid currentColor;
  transition: transform .2s;
}
.quality-caret.open { transform: rotate(180deg); }
.quality-footer {
  margin-top: 12px;
  text-align: right;
}

.quality-card {
  position: absolute;
  right: 0;
  top: calc(100% + 8px);
  z-index: 20;
  width: 520px;
  max-width: 90vw;
  background: #fff;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  padding: 18px 20px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
}
.quality-tip {
  color: #999;
  font-size: 14px;
  padding: 8px 0;
}
.quality-error {
  color: #cf1322;
}
.quality-overview {
  display: flex;
  align-items: center;
  gap: 28px;
}
.level-box {
  flex: 0 0 96px;
  text-align: center;
  border-radius: 8px;
  padding: 12px 8px;
  background: #f6ffed;
  border: 1px solid #b7eb8f;
}
.level-box.level-中 {
  background: #fffbe6;
  border-color: #ffe58f;
}
.level-box.level-低 {
  background: #fff2f0;
  border-color: #ffccc7;
}
.level-value {
  font-size: 30px;
  font-weight: 700;
  color: #52c41a;
  line-height: 1.1;
}
.level-中 .level-value { color: #faad14; }
.level-低 .level-value { color: #ff4d4f; }
.level-label {
  font-size: 12px;
  color: #888;
  margin-top: 6px;
}
.dimension-bars {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px 24px;
}
.dimension-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.dimension-name {
  flex: 0 0 52px;
  font-size: 13px;
  color: #555;
}
.dimension-track {
  flex: 1;
  height: 8px;
  background: #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}
.dimension-fill {
  height: 100%;
  background: linear-gradient(90deg, #85a5ff, #2f54eb);
  border-radius: 4px;
  transition: width 0.3s;
}
.dimension-score {
  flex: 0 0 20px;
  font-size: 13px;
  color: #333;
  text-align: right;
}
.quality-summary {
  margin-top: 14px;
  font-size: 14px;
  color: #444;
  line-height: 1.7;
  background: #fafafa;
  border-radius: 6px;
  padding: 10px 14px;
}
.quality-suggestions {
  margin-top: 12px;
  font-size: 14px;
  color: #444;
  line-height: 1.7;
}
.suggest-title {
  font-weight: 600;
  color: #222;
  margin-bottom: 4px;
}
.quality-suggestions ol {
  margin: 0;
  padding-left: 20px;
}
.quality-suggestions li {
  margin: 2px 0;
}

.flex-view {
  display: -webkit-box;
  display: -ms-flexbox;
  display: flex;
}

.edit-view {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 32px;

  .item {
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: flex-start;
    margin: 0;
    padding: 14px 0;
    border-bottom: 1px solid #f2f4f7;
    min-width: 0;

    .label {
      width: 92px;
      flex: none;
      color: #152844;
      font-weight: 600;
      font-size: 14px;
      line-height: 40px;
    }

    .right-box {
      -webkit-box-flex: 1;
      -ms-flex: 1;
      flex: 1;
      min-width: 0;
    }

    .avatar {
      width: 64px;
      height: 64px;
      border-radius: 50%;
      margin-right: 16px;
      object-fit: cover;
      border: 2px solid #eef4ff;
    }

    .avatar-box {
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;
    }

    .change-tips {
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;
      -ms-flex-wrap: wrap;
      flex-wrap: wrap;
    }

    label {
      color: #4684e2;
      font-size: 14px;
      line-height: 22px;
      height: 22px;
      cursor: pointer;
      width: auto;
      display: block;
      font-weight: 500;
    }

    .tip {
      color: #999;
      font-size: 12px;
      line-height: 16px;
      height: auto;
      margin: 4px 0 0;
      width: 100%;
    }

    .input-dom {
      width: 100%;
      background: #fff;
      border: 1px solid #dfe6f0;
      border-radius: 6px;
      box-sizing: border-box;
      height: 40px;
      line-height: 40px;
      font-size: 14px;
      color: #152844;
      padding: 0 14px;
      transition: all 0.2s;

      &::placeholder {
        color: #b3bcc9;
      }
      &:hover {
        border-color: #a9c6f5;
      }
      &:focus {
        border-color: #4684e2;
        box-shadow: 0 0 0 3px rgba(70, 132, 226, 0.12);
      }
    }

    .intro {
      resize: none;
      background: #f8fafb;
      width: 100%;
      padding: 8px 12px;
      height: 82px;
      line-height: 22px;
      font-size: 14px;
      color: #152844;
    }

    a {
      color: #4684e2;
    }
  }

  .full-row {
    grid-column: 1 / -1;
  }

  /* 多段经历编辑区 */
  .exp-section {
    flex-direction: column;
    align-items: stretch;

    .exp-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;

      .label {
        line-height: 32px;
      }
      .exp-add {
        padding: 0;
        height: 32px;
      }
    }

    .exp-card {
      border: 1px solid #eef0f3;
      border-radius: 8px;
      padding: 12px 16px 4px;
      margin-bottom: 12px;
      background: #fafbfc;

      .exp-card-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 8px;

        .exp-index {
          font-size: 13px;
          font-weight: 600;
          color: #152844;
        }

        .highest-tag {
          margin-right: auto;
          margin-left: 8px;
        }
      }

      .exp-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        column-gap: 24px;
      }

      .exp-grid-3 {
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }

      .exp-field {
        margin-bottom: 12px;
        min-width: 0;

        .ef-label {
          display: block;
          font-size: 12px;
          color: #8a94a6;
          margin-bottom: 4px;
        }

        .exp-range {
          display: flex;
          align-items: center;
          gap: 8px;

          .exp-sep {
            color: #b3bcc9;
          }
        }
      }

      .exp-field-full {
        grid-column: 1 / -1;
      }

      .exp-field-highest {
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        gap: 8px;
        white-space: nowrap;

        .ef-label {
          margin-bottom: 0;
          white-space: nowrap;
          flex: none;
        }

        :deep(.ant-radio-group) {
          display: inline-flex;
          flex-wrap: nowrap;
          white-space: nowrap;
        }
      }
    }

    .exp-empty {
      color: #a1adc5;
      font-size: 13px;
      padding: 16px 0;
      text-align: center;
      background: #fafbfc;
      border: 1px dashed #e3e8ef;
      border-radius: 8px;
    }
  }


  .upload-box {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;

    .file-tip {
      width: auto;
      margin: 0;
    }

    .download-link {
      margin: 0;
      color: #4684e2;
    }
  }

  /* 表单控件统一高度与圆角 */
  .form-control {
    width: 100%;
  }

  :deep(.ant-select-selector),
  :deep(.ant-cascader-input),
  :deep(.ant-input) {
    border-radius: 6px !important;
  }

  :deep(.ant-select),
  :deep(.ant-cascader) {
    width: 100%;
  }

  :deep(.ant-select-selector),
  :deep(.ant-cascader .ant-input),
  :deep(.ant-input-group-addon) {
    min-height: 40px;
  }

  /* 选择框/级联框：让已选文字与占位符垂直居中 */
  :deep(.ant-select-selector) {
    align-items: center !important;
  }
  :deep(.ant-select-selection-item),
  :deep(.ant-select-selection-placeholder) {
    line-height: 38px !important;
  }
  /* 单选模式下输入框也保持居中 */
  :deep(.ant-select-single .ant-select-selector .ant-select-selection-search-input) {
    height: 38px !important;
    line-height: 38px !important;
  }

  /* 标签/多选模式（期望岗位）：标签垂直居中，整体高度自适应 */
  :deep(.ant-select-multiple .ant-select-selector) {
    align-items: center !important;
    padding: 2px 6px !important;
  }
  :deep(.ant-select-multiple .ant-select-selection-item) {
    line-height: 22px !important;
  }

  /* 大文本框：统一内边距，与其他输入框风格一致 */
  :deep(textarea.ant-input) {
    padding: 8px 12px !important;
    line-height: 22px !important;
    resize: vertical;
  }

  /* 月份选择器：高度 40px 与其他输入框一致，文字垂直居中 */
  :deep(.ant-picker) {
    width: 100%;
    height: 40px;
    border-radius: 6px;
  }
  :deep(.ant-picker-input input) {
    line-height: 38px !important;
  }

  :deep(.ant-btn) {
    border-radius: 6px;
  }

  .save {
    grid-column: 1 / -1;
    justify-self: start;
    margin-top: 24px;
    background: #4684e2;
    border: 1px solid #4684e2;
    border-radius: 6px;
    min-width: 96px;
    height: 40px;
    padding: 0 28px;
    font-size: 14px;
    color: #fff;
    outline: none;
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      background: #3a72c9;
      border-color: #3a72c9;
    }
  }
}

@media (max-width: 1000px) {
  .edit-view {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
