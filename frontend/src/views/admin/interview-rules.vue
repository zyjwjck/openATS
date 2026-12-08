<script setup lang="ts">
import { onMounted, ref, reactive, computed } from 'vue'
import { message } from 'ant-design-vue'
import { listApi as companyList } from '/@/api/admin/company'
import {
  transitionListApi, transitionCreateApi, transitionUpdateApi, transitionDeleteApi,
  transitionApplyTemplateApi,
} from '/@/api/index/interview'

const loading = ref(false)
const rows = ref<any[]>([])
const companies = ref<any[]>([])
const selectedCompany = ref<any>(undefined)
const STATUS_OPTIONS = ['INVITED', 'ACCEPTED', 'INTERVIEWED', 'EVALUATED', 'PASSED', 'REJECTED']
const STATUS_LABEL: Record<string, string> = {
  INVITED: '已邀约', ACCEPTED: '已接受', INTERVIEWED: '已面试',
  EVALUATED: '已评价', PASSED: '已通过', REJECTED: '已淘汰',
}

// ---- 模板定义 ----
// 每套模板是一组状态跳转规则，套用时替换当前公司的全部规则
const buildRule = (
  from: string, to: string, action: string,
  enforce: 'hard' | 'soft' = 'hard',
  actor_types: string[] = ['hr', 'interviewer', 'candidate'],
  require_confirm = false,
) => ({ from_status: from, to_status: to, action_label: action, enforce, actor_types, require_confirm })

const TEMPLATES: Record<string, { name: string; desc: string; tag: string; rules: any[] }> = {
  standard: {
    name: '标准流程（推荐）',
    tag: '推荐',
    desc: '邀约 → 接受 → 面试 → 评价 → 通过/淘汰。全部硬校验，候选人可在线接受，HR 也可电话确认。',
    rules: [
      buildRule('INVITED', 'ACCEPTED', '候选人接受邀约', 'hard', ['candidate']),
      buildRule('INVITED', 'ACCEPTED', 'HR电话确认接受', 'hard', ['hr'], true),
      buildRule('ACCEPTED', 'INTERVIEWED', '标记已面试', 'hard', ['hr', 'interviewer']),
      buildRule('INTERVIEWED', 'EVALUATED', '提交面试结果', 'hard', ['interviewer']),
      buildRule('EVALUATED', 'PASSED', '面试通过', 'hard', ['hr', 'interviewer']),
      buildRule('EVALUATED', 'REJECTED', '面试淘汰', 'hard', ['hr', 'interviewer']),
    ],
  },
  loose: {
    name: '宽松流程',
    tag: '灵活',
    desc: '所有跳转使用软约束——允许任何状态跳转，但会在时间线中标记"越规则跳转"供事后审计。适合流程还在探索期的公司。',
    rules: [
      buildRule('INVITED', 'ACCEPTED', '候选人接受邀约', 'soft', ['candidate']),
      buildRule('ACCEPTED', 'INTERVIEWED', '标记已面试', 'soft', ['hr', 'interviewer']),
      buildRule('INTERVIEWED', 'EVALUATED', '提交面试结果', 'soft', ['interviewer']),
      buildRule('EVALUATED', 'PASSED', '面试通过', 'soft', ['hr', 'interviewer']),
      buildRule('EVALUATED', 'REJECTED', '面试淘汰', 'soft', ['hr', 'interviewer']),
    ],
  },
}

const templateApplying = ref('')

const applyTemplate = async (key: string) => {
  if (!selectedCompany.value) {
    message.warn('请先选择公司')
    return
  }
  templateApplying.value = key
  try {
    const res = await transitionApplyTemplateApi({
      company_id: selectedCompany.value,
      rules: TEMPLATES[key].rules,
    })
    message.success(res?.msg || `已套用「${TEMPLATES[key].name}」`)
    await load()
  } catch (err: any) {
    message.warn(err?.msg || '套用模板失败')
  } finally {
    templateApplying.value = ''
  }
}

const loadCompanies = async () => {
  try {
    const res = await companyList({})
    companies.value = (res?.data || []).map((c: any) => ({ label: c.title, value: c.id }))
    if (companies.value.length && !selectedCompany.value) {
      selectedCompany.value = companies.value[0].value
      await load()
    }
  } catch (e) {
    message.warn('加载公司列表失败')
  }
}

const load = async () => {
  if (!selectedCompany.value) return
  loading.value = true
  try {
    const res = await transitionListApi({ company_id: selectedCompany.value })
    rows.value = res?.data || []
  } catch (e) {
    message.warn('加载规则失败')
  } finally {
    loading.value = false
  }
}

const editVisible = ref(false)
const editing = ref(false)
const submitLoading = ref(false)
const form = reactive<any>({
  id: undefined, company_id: undefined, from_status: 'INVITED', to_status: 'ACCEPTED',
  action_label: '', enforce: 'hard', actor_types: [], require_confirm: false, sort_order: 0,
})

const openAdd = () => {
  editing.value = false
  Object.assign(form, {
    id: undefined, company_id: selectedCompany.value, from_status: 'INVITED', to_status: 'ACCEPTED',
    action_label: '', enforce: 'hard', actor_types: [], require_confirm: false, sort_order: 0,
  })
  editVisible.value = true
}

const openEdit = (r: any) => {
  editing.value = true
  Object.assign(form, {
    id: r.id, company_id: r.company, from_status: r.from_status, to_status: r.to_status,
    action_label: r.action_label, enforce: r.enforce, actor_types: r.actor_types || [],
    require_confirm: r.require_confirm, sort_order: r.sort_order,
  })
  editVisible.value = true
}

const submit = async () => {
  if (!form.from_status || !form.to_status) {
    message.warn('请填写来源状态与目标状态')
    return
  }
  submitLoading.value = true
  try {
    const payload = {
      company: form.company_id, from_status: form.from_status, to_status: form.to_status,
      action_label: form.action_label, enforce: form.enforce, actor_types: form.actor_types,
      require_confirm: form.require_confirm, sort_order: form.sort_order,
    }
    if (editing.value) {
      await transitionUpdateApi({ id: form.id }, payload)
    } else {
      await transitionCreateApi(payload)
    }
    message.success('保存成功')
    editVisible.value = false
    await load()
  } catch (err: any) {
    message.warn(err?.msg || '保存失败')
  } finally {
    submitLoading.value = false
  }
}

const remove = async (r: any) => {
  try {
    await transitionDeleteApi({ ids: String(r.id) })
    message.success('删除成功')
    await load()
  } catch (err: any) {
    message.warn(err?.msg || '删除失败')
  }
}

const actorText = (actors: string[]) => (actors || []).join('、') || '不限'
const statusLabel = (s: string) => STATUS_LABEL[s] || s
const currentCompanyName = computed(() =>
  companies.value.find((c: any) => c.value === selectedCompany.value)?.label || '')

onMounted(loadCompanies)
</script>

<template>
  <div class="interview-rules">
    <div class="rules-header">
      <h2>面试流转规则</h2>
      <a-select v-model:value="selectedCompany" :options="companies" placeholder="选择公司" style="width: 240px" @change="load" />
      <a-button type="primary" @click="openAdd">新增规则</a-button>
    </div>

    <!-- 功能介绍 -->
    <a-collapse class="intro-alert">
      <a-collapse-panel key="intro" header="这是做什么的？" :show-header="true">
        <div class="intro-body">
          <p>这里配置<strong>「{{ currentCompanyName || '当前公司' }}」</strong>的面试流程规则：一场面试从邀约到出结果，会经历下面几个状态节点。每条规则定义"从哪个状态 → 到哪个状态"，以及谁可以做、校验是否严格。</p>
          <div class="flow">
            <span v-for="(s, i) in ['INVITED', 'ACCEPTED', 'INTERVIEWED', 'EVALUATED']" :key="s">
              <a-tag color="blue">{{ statusLabel(s) }}</a-tag>
              <span v-if="i < 3" class="arrow">→</span>
            </span>
            <span class="arrow">→</span>
            <a-tag color="green">通过</a-tag>
            <span class="arrow">/</span>
            <a-tag color="red">淘汰</a-tag>
          </div>
          <ul class="intro-list">
            <li><b>硬校验</b>：不符合规则的状态跳转会被系统直接拒绝。适合流程固定的公司。</li>
            <li><b>软约束</b>：允许任何跳转，但会在流转时间线里标记"越规则跳转"，供事后查看。适合流程还在调整的公司。</li>
            <li><b>允许角色</b>：HR / 面试官 / 候选人中，哪些人能执行这一步（不选则不限）。</li>
            <li><b>需电话确认</b>：开启后 HR 必须勾选"已与候选人电话确认"才能推进，候选人不能自行接受。</li>
            <li><b>怎么开始</b>：直接点下面的<strong>模板按钮</strong>一键套用，再按需要微调；也可以点"新增规则"自己配。</li>
          </ul>
        </div>
      </a-collapse-panel>
    </a-collapse>

    <!-- 模板 -->
    <a-card size="small" class="template-card" title="快速套用模板" extra="套用后会替换该公司现有全部规则">
      <div class="template-list">
        <div v-for="(tpl, key) in TEMPLATES" :key="key" class="template-item">
          <div class="tpl-head">
            <span class="tpl-name">{{ tpl.name }}</span>
            <a-tag :color="key === 'standard' ? 'green' : 'orange'">{{ tpl.tag }}</a-tag>
          </div>
          <p class="tpl-desc">{{ tpl.desc }}</p>
          <div class="tpl-foot">
            <span class="tpl-count">{{ tpl.rules.length }} 条规则</span>
            <a-button
              size="small"
              type="primary"
              :loading="templateApplying === key"
              @click="applyTemplate(key as string)"
            >套用</a-button>
          </div>
        </div>
      </div>
    </a-card>

    <!-- 规则表 -->
    <a-divider orientation="left">当前规则（{{ rows.length }} 条）</a-divider>
    <a-spin :spinning="loading">
      <a-table :data-source="rows" row-key="id" size="middle" :pagination="false">
        <a-table-column title="ID" data-index="id" :width="70" />
        <a-table-column title="来源状态" :width="130">
          <template #default="{ record }"><a-tag>{{ statusLabel(record.from_status) }}</a-tag></template>
        </a-table-column>
        <a-table-column title="目标状态" :width="130">
          <template #default="{ record }"><a-tag>{{ statusLabel(record.to_status) }}</a-tag></template>
        </a-table-column>
        <a-table-column title="动作" data-index="action_label" :width="140" />
        <a-table-column title="约束" data-index="enforce" :width="100">
          <template #default="{ record }">
            <a-tag :color="record.enforce === 'hard' ? 'red' : 'orange'">{{ record.enforce === 'hard' ? '硬校验' : '软约束' }}</a-tag>
          </template>
        </a-table-column>
        <a-table-column title="允许角色" :width="160">
          <template #default="{ record }">{{ actorText(record.actor_types) }}</template>
        </a-table-column>
        <a-table-column title="需确认" data-index="require_confirm" :width="90">
          <template #default="{ record }">{{ record.require_confirm ? '是' : '否' }}</template>
        </a-table-column>
        <a-table-column title="排序" data-index="sort_order" :width="80" />
        <a-table-column title="操作" :width="120">
          <template #default="{ record }">
            <a @click="openEdit(record)">编辑</a>
            <a-divider type="vertical" />
            <a-popconfirm title="确定删除?" ok-text="是" cancel-text="否" @confirm="remove(record)">
              <a class="danger-link">删除</a>
            </a-popconfirm>
          </template>
        </a-table-column>
      </a-table>
      <a-empty v-if="!rows.length" description="该公司暂无流转规则，可点上方模板一键套用" />
    </a-spin>

    <a-modal
      v-model:visible="editVisible"
      :title="(editing ? '编辑' : '新增') + '流转规则'"
      :confirm-loading="submitLoading"
      ok-text="保存"
      cancel-text="取消"
      @ok="submit"
    >
      <a-form :label-col="{ span: 6 }" :wrapper-col="{ span: 17 }">
        <a-form-item label="来源状态">
          <a-select v-model:value="form.from_status" :options="STATUS_OPTIONS.map(s => ({ label: statusLabel(s), value: s }))" />
        </a-form-item>
        <a-form-item label="目标状态">
          <a-select v-model:value="form.to_status" :options="STATUS_OPTIONS.map(s => ({ label: statusLabel(s), value: s }))" />
        </a-form-item>
        <a-form-item label="动作名称">
          <a-input v-model:value="form.action_label" placeholder="如：确认接受" />
        </a-form-item>
        <a-form-item label="约束类型">
          <a-select v-model:value="form.enforce" :options="[{ label: '硬校验（越界拒绝）', value: 'hard' }, { label: '软约束（放行并记录）', value: 'soft' }]" />
        </a-form-item>
        <a-form-item label="允许角色">
          <a-select v-model:value="form.actor_types" mode="multiple" :options="[
            { label: 'HR', value: 'hr' }, { label: '面试官', value: 'interviewer' }, { label: '候选人', value: 'candidate' },
          ]" placeholder="不限则不选" />
        </a-form-item>
        <a-form-item label="需电话确认">
          <a-switch v-model:checked="form.require_confirm" />
        </a-form-item>
        <a-form-item label="排序">
          <a-input-number v-model:value="form.sort_order" :min="0" style="width: 100%" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<style scoped>
.interview-rules { max-width: 1200px; }
.rules-header { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.rules-header h2 { margin: 0 auto 0 0; font-size: 20px; color: #152844; }
.danger-link { color: #f5222d; }

.intro-alert { margin-bottom: 16px; }
.intro-title { font-weight: 600; font-size: 14px; }
.intro-body { font-size: 13px; color: #444; line-height: 1.7; }
.intro-body p { margin: 0 0 8px; }
.flow { margin: 10px 0; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.arrow { color: #999; font-weight: 600; }
.intro-list { margin: 8px 0 0; padding-left: 20px; }
.intro-list li { margin: 3px 0; }

.template-card { margin-bottom: 16px; }
.template-list { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }
.template-item { border: 1px solid #e8e8e8; border-radius: 6px; padding: 12px; background: #fafafa; }
.tpl-head { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.tpl-name { font-weight: 600; font-size: 14px; color: #152844; }
.tpl-desc { font-size: 12px; color: #666; line-height: 1.6; min-height: 56px; margin: 0 0 8px; }
.tpl-foot { display: flex; align-items: center; justify-content: space-between; }
.tpl-count { font-size: 12px; color: #999; }
</style>