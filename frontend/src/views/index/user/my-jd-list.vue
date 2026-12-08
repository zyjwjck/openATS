<template>
  <PageCard>
      <PageHeader title="岗位管理" :subtitle="`共 ${visibleRows.length} 条记录`">
        <div class="head-actions">
          <a-input
            v-model:value="state.keyword"
            allow-clear
            placeholder="输入关键词搜索"
            style="width: 220px"
            @pressEnter="loadRows"
          />
          <a-button @click="loadRows">搜索</a-button>
          <a-button type="primary" @click="openCreateForm">新增岗位</a-button>
          <a-popconfirm
            title="确定删除选中项?"
            ok-text="是"
            cancel-text="否"
            @confirm="removeSelected"
          >
            <a-button danger :disabled="state.selectedRowKeys.length === 0">批量删除</a-button>
          </a-popconfirm>
        </div>
      </PageHeader>

      <div class="filter-bar">
        <a-select
          v-model:value="state.filters.status"
          placeholder="请选择状态"
          allow-clear
          style="width: 110px"
          :options="statusOptions"
        />
        <a-select
          v-model:value="state.filters.jd_type"
          placeholder="请选择岗位类型"
          allow-clear
          show-search
          option-filter-prop="label"
          style="width: 130px"
          :options="jdTypeOptions"
        />
        <a-select
          v-model:value="state.filters.education"
          placeholder="请选择学历"
          allow-clear
          show-search
          option-filter-prop="label"
          style="width: 120px"
          :options="educationOptions"
        />
        <a-input
          v-model:value="state.filters.location"
          placeholder="输入地点关键词"
          allow-clear
          style="width: 150px"
          @pressEnter="loadRows"
        />
        <a-button type="primary" @click="loadRows">筛选</a-button>
        <a-button @click="clearFilters">重置</a-button>
      </div>

      <a-table
        size="middle"
        rowKey="id"
        :loading="state.loading"
        :columns="columns"
        :data-source="visibleRows"
        :row-selection="rowSelection"
        :scroll="{ x: 'max-content' }"
        :pagination="{
          pageSize: state.pageSize,
          showSizeChanger: false,
          showTotal: (total) => `共 ${total} 条`,
        }"
      >
        <template #bodyCell="{ record, column }">
          <template v-if="column.key === 'create_time'">
            <span>{{ formatDate(record.create_time) }}</span>
          </template>
          <template v-if="column.key === 'jd_type'">
            <a-tag color="blue">{{ cellText(record.jd_type) }}</a-tag>
          </template>
          <template v-if="column.key === 'recruit_type_titles'">
            <span>{{ cellText(record.recruit_type_titles) }}</span>
          </template>
          <template v-if="column.key === 'status'">
            <a-tag :color="String(record.status) === '0' ? 'green' : 'default'">
              {{ String(record.status) === '0' ? '上架' : '下架' }}
            </a-tag>
          </template>
          <template v-if="column.key === 'operation'">
            <span class="row-actions">
              <a @click="openEditForm(record)">编辑</a>
              <a-divider type="vertical" />
              <a v-if="applicationCount(record) > 0" class="resume-count" @click="goResumes(record)">
                {{ applicationText(record) }}
              </a>
              <a v-else class="resume-count resume-count-empty">0份简历</a>
              <a-divider type="vertical" />
              <a-dropdown trigger="click">
                <a class="more-action">更多操作 <DownOutlined /></a>
                <template #overlay>
                  <a-menu @click="(event) => runAction(record, event.key)">
                    <a-menu-item key="online" :disabled="String(record.status) === '0'">
                      {{ String(record.status) === '0' ? '已上架' : '上架' }}
                    </a-menu-item>
                    <a-menu-item key="offline" :disabled="String(record.status) !== '0'">
                      {{ String(record.status) === '0' ? '下架' : '已下架' }}
                    </a-menu-item>
                    <a-menu-divider />
                    <a-menu-item key="copy">复制</a-menu-item>
                    <a-menu-item key="delete" class="menu-danger">删除</a-menu-item>
                  </a-menu>
                </template>
              </a-dropdown>
            </span>
          </template>
        </template>
      </a-table>

      <!-- 弹窗区域 -->
      <a-modal
        :visible="editDialog.visible"
        :title="editDialog.caption"
        width="880px"
        ok-text="确认"
        cancel-text="取消"
        @ok="submitForm"
        @cancel="editDialog.visible = false"
        :destroyOnClose="true"
      >
        <a-form ref="editFormRef" layout="vertical" :model="editForm" :rules="editRules">
          <a-form-item label="岗位名称" name="title">
            <a-input placeholder="请输入" v-model:value="editForm.title" />
          </a-form-item>
          <div class="form-grid">
            <a-form-item label="分类" name="classification">
              <a-select placeholder="请选择" allowClear :options="classificationList"
                :field-names="{ label: 'title', value: 'id' }"
                v-model:value="editForm.classification" />
            </a-form-item>
            <a-form-item label="岗位标签">
              <a-select mode="multiple" placeholder="请选择岗位标签" allowClear v-model:value="editForm.label"
                :options="labelList.map(i => ({ label: i.title, value: i.id }))" />
            </a-form-item>
            <a-form-item label="招聘类型">
              <a-select mode="multiple" placeholder="可多选（校招/社招），默认不选" allowClear v-model:value="editForm.recruit_types"
                :options="recruitTypeList.map(i => ({ label: i.title, value: i.id }))" />
            </a-form-item>
            <a-form-item label="技能标签">
              <a-select mode="tags" placeholder="选择或输入技能，如 Java、Python、MySQL" allowClear
                show-search :max-tag-count="6" :options="skillOptions" v-model:value="editForm.skills" />
            </a-form-item>
            <a-form-item label="工作地点">
              <a-input placeholder="请输入" v-model:value="editForm.location" />
            </a-form-item>
            <a-form-item label="岗位类型">
              <a-select placeholder="请选择" allowClear v-model:value="editForm.jd_type"
                :options="jdTypeOptions" />
            </a-form-item>
            <a-form-item label="年龄要求">
              <a-select placeholder="请选择" allowClear v-model:value="editForm.age"
                :options="ageOptions" />
            </a-form-item>
            <a-form-item label="薪资下限(k)">
              <a-input-number style="width: 100%" :min="0" placeholder="如 20" v-model:value="editForm.salary_min" />
            </a-form-item>
            <a-form-item label="薪资上限(k)">
              <a-input-number style="width: 100%" :min="0" placeholder="如 35" v-model:value="editForm.salary_max" />
            </a-form-item>
            <a-form-item label="学历要求">
              <a-select placeholder="请选择" allowClear v-model:value="editForm.education"
                :options="educationOptions" />
            </a-form-item>
            <a-form-item label="经验要求">
              <a-select placeholder="请选择" allowClear v-model:value="editForm.work_expe"
                :options="experienceOptions" />
            </a-form-item>
            <a-form-item label="状态">
              <a-select placeholder="请选择" allowClear v-model:value="editForm.status"
                :options="statusOptions" />
            </a-form-item>
          </div>
          <a-form-item label="岗位职责">
            <a-textarea placeholder="请填写岗位职责" :rows="3" v-model:value="editForm.responsibilities" />
          </a-form-item>
          <a-form-item label="任职要求">
            <a-textarea placeholder="请填写任职要求" :rows="3" v-model:value="editForm.requirements" />
          </a-form-item>
        </a-form>
      </a-modal>
  </PageCard>
</template>


<script setup lang="ts">
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { FormInstance, message, Modal } from 'ant-design-vue';
import { createApi, listUserJdApi, updateApi, updateStatusApi, deleteApi } from '/@/api/index/jd';
import { listUserCompanyApi } from '/@/api/index/company';
import {listApi as listClassificationApi} from '/@/api/admin/classification'
import {listApi as listLabelApi} from '/@/api/admin/label'
import {listApi as listRecruitTypeApi} from '/@/api/index/recruit_type'
import { DownOutlined } from '@ant-design/icons-vue';
import PageHeader from '/@/views/index/components/page-header.vue';
import PageCard from '/@/views/index/components/page-card.vue';
import {useUserStore} from "/@/store";
const userStore = useUserStore();
const router = useRouter();

const statusOptions = [
  { label: '上架', value: '0' },
  { label: '下架', value: '1' },
];
const jdTypeOptions = ['全职', '兼职', '实习', '实习生', '临时'].map((v) => ({ label: v, value: v }));
const educationOptions = ['不限', '高中', '中专', '专科', '本科', '硕士', '博士'].map((v) => ({ label: v, value: v }));
const ageOptions = ['不限', '18-25', '25-35', '35-45', '45岁以上'].map((v) => ({ label: v, value: v }));
const experienceOptions = ['不限', '1-3年', '3-5年', '5年以上'].map((v) => ({ label: v, value: v }));

const columns = reactive([
  { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
  { title: '岗位名称', dataIndex: 'title', key: 'title', width: 160 },
  { title: '分类', dataIndex: 'classification_title', key: 'classification_title', width: 110 },
  { title: '岗位类型', dataIndex: 'jd_type', key: 'jd_type', width: 100 },
  { title: '薪资', dataIndex: 'salary', key: 'salary', width: 110 },
  { title: '地点', dataIndex: 'location', key: 'location', width: 110 },
  { title: '学历', dataIndex: 'education', key: 'education', width: 90 },
  { title: '年龄', dataIndex: 'age', key: 'age', width: 90 },
  { title: '经验', dataIndex: 'work_expe', key: 'work_expe', width: 100 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 90 },
  { title: '招聘类型', dataIndex: 'recruit_type_titles', key: 'recruit_type_titles', width: 120 },
  { title: '创建时间', dataIndex: 'create_time', key: 'create_time', width: 110 },
  {
    title: '操作',
    dataIndex: 'action',
    key: 'operation',
    align: 'center',
    fixed: 'right',
    width: 210,
  },
]);

const skillOptions = ref<any[]>([])
const formatDate = (value: any) => {
  if (value === undefined || value === null || value === '') return '--';
  const matched = String(value).match(/^\d{4}-\d{2}-\d{2}/);
  return matched ? matched[0] : value;
};

const cellText = (value: any) => {
  if (value === undefined || value === null || value === '') return '--';
  if (Array.isArray(value)) return value.length ? value.join('、') : '--';
  return value;
};

const applicationCount = (record: any) => Number(record.application_count || 0);
const applicationText = (record: any) => {
  const count = applicationCount(record);
  return count > 99 ? '99+份简历' : `${count}份简历`;
};

const state = reactive({
  rows: [] as any[],
  loading: false,
  keyword: '',
  selectedRowKeys: [] as any[],
  pageSize: 10,
  page: 1,
  filters: {
    status: undefined as any,
    jd_type: undefined as any,
    education: undefined as any,
    location: '',
  },
});

const visibleRows = computed(() => {
  const keyword = state.keyword?.trim().toLowerCase();
  const location = state.filters.location?.trim().toLowerCase();
  return state.rows.filter((item: any) => {
    if (keyword && !JSON.stringify(item).toLowerCase().includes(keyword)) return false;
    if (state.filters.status !== undefined && state.filters.status !== null && state.filters.status !== ''
      && String(item.status) !== String(state.filters.status)) return false;
    if (state.filters.jd_type && item.jd_type !== state.filters.jd_type) return false;
    if (state.filters.education && item.education !== state.filters.education) return false;
    if (location && !String(item.location || '').toLowerCase().includes(location)) return false;
    return true;
  });
});

const classificationList = ref<any[]>([])
const labelList = ref<any[]>([])
const recruitTypeList = ref<any[]>([])

const editDialog = reactive({
  visible: false,
  isEdit: false,
  caption: '',
});

const editForm = reactive({
  id: undefined,
  title: undefined,
  classification: undefined,
  label: [] as any[],
  recruit_types: [] as any[],
  status: undefined,
  location: undefined,
  jd_type: undefined,
  age: undefined,
  salary_min: undefined,
  salary_max: undefined,
  work_expe: undefined,
  education: undefined,
  responsibilities: undefined,
  requirements: undefined,
  skills: [] as any[],
});

const editRules = {
  title: [{ required: true, message: '请输入名称', trigger: 'change' }],
  classification: [{ required: true, message: '请选择分类', trigger: 'change' }],
};

const editFormRef = ref<FormInstance>();

const loadRows = () => {
  state.loading = true;
  listUserJdApi({ userId: userStore.user_id })
    .then((res) => {
      state.loading = false;
      state.rows = Array.isArray(res.data) ? res.data : [];
    })
    .catch((err) => {
      state.loading = false;
      console.log(err);
    });
}

const loadCategories = () => {
  listClassificationApi({}).then(res => { classificationList.value = res.data });
}
const loadLabels = () => {
  listLabelApi({ type: 'label' }).then(res => {
    labelList.value = (res.data || []).map((item, index) => ({ ...item, index: index + 1 }))
  })
}
const loadRecruitTypes = () => {
  listRecruitTypeApi({}).then(res => { recruitTypeList.value = res.data });
}
const loadSkillOptions = () => {
  listLabelApi({ type: 'skill' }).then(res => {
    skillOptions.value = (res.data || []).map((t: any) => ({ label: t.title, value: t.title }))
  }).catch(() => { skillOptions.value = [] });
}

onMounted(() => {
  loadRows();
  loadCategories();
  loadLabels();
  loadRecruitTypes();
  loadSkillOptions();
});

const clearFilters = () => {
  state.keyword = '';
  state.filters.status = undefined;
  state.filters.jd_type = undefined;
  state.filters.education = undefined;
  state.filters.location = '';
};

const rowSelection = computed(() => ({
  selectedRowKeys: state.selectedRowKeys,
  onChange: (selectedRowKeys: (string | number)[]) => {
    state.selectedRowKeys = selectedRowKeys as any[];
  },
}));

const resetEditForm = () => {
  editFormRef.value?.resetFields();
  Object.keys(editForm).forEach(key => {
    if (Array.isArray(editForm[key])) editForm[key] = [];
    else editForm[key] = undefined;
  });
};

const openCreateForm = () => {
  resetEditForm();
  editDialog.isEdit = false;
  editDialog.caption = '新增';
  editDialog.visible = true;
};

const openEditForm = (record: any) => {
  resetEditForm();
  editDialog.isEdit = true;
  editDialog.caption = '岗位编辑';
  Object.keys(record).forEach(key => {
    if (editForm[key] !== undefined && record[key] !== undefined && record[key] !== null) {
      editForm[key] = Array.isArray(record[key]) ? [...record[key]] : record[key];
    }
  });
  editDialog.visible = true;
};

const changeStatus = (record: any, status: '0' | '1') => {
  updateStatusApi({ id: record.id, status, userId: userStore.user_id })
    .then(() => {
      message.success(status === '0' ? '已上架' : '已下架');
      record.status = status;
    })
    .catch((err) => { message.error(err.msg || '操作失败'); });
};

const confirmDelete = (record: any) => {
  deleteApi({ ids: record.id }).then(() => loadRows())
    .catch((err) => { message.error(err.msg || '操作失败'); });
};

const goResumes = (record: any) => {
  router.push({ name: 'receivedResumeList', query: { jdId: String(record.id), jdTitle: record.title || '' } });
};

const normalizeSalaryK = (value: any) => {
  const num = Number(value);
  if (!Number.isFinite(num)) return value;
  return num >= 1000 ? num / 1000 : num;
};

const duplicateRow = (record: any) => {
  resetEditForm();
  editDialog.isEdit = false;
  editDialog.caption = '复制岗位';
  ['title', 'classification', 'label', 'recruit_types', 'location', 'jd_type', 'age',
   'salary_min', 'salary_max', 'work_expe', 'education', 'responsibilities', 'requirements', 'skills'].forEach(key => {
    if (record[key] !== undefined && record[key] !== null) {
      editForm[key] = Array.isArray(record[key]) ? [...record[key]] : record[key];
    }
  });
  editForm.id = undefined;
  editForm.title = `${record.title || '岗位'}（副本）`;
  editForm.status = '1';
  editForm.salary_min = normalizeSalaryK(record.salary_min);
  editForm.salary_max = normalizeSalaryK(record.salary_max);
  editDialog.visible = true;
};

const runAction = (record: any, key: string) => {
  const online = String(record.status) === '0';
  if (key === 'online' && !online) {
    Modal.confirm({
      title: '确定上架该岗位？上架后将展示在招聘前台',
      okText: '是', cancelText: '否',
      onOk: () => changeStatus(record, '0'),
    });
  } else if (key === 'offline' && online) {
    changeStatus(record, '1');
  } else if (key === 'copy') {
    duplicateRow(record);
  } else if (key === 'delete') {
    Modal.confirm({
      title: '确定删除?', okText: '是', cancelText: '否',
      onOk: () => confirmDelete(record),
    });
  }
};

const removeSelected = () => {
  if (state.selectedRowKeys.length <= 0) {
    message.warn('请勾选删除项');
    return;
  }
  deleteApi({ ids: state.selectedRowKeys.join(',') })
    .then(() => {
      message.success('删除成功');
      state.selectedRowKeys = [];
      loadRows();
    })
    .catch((err) => { message.error(err.msg || '操作失败'); });
};

const buildPayload = () => {
  const fd = new FormData();
  if (editDialog.isEdit) fd.append('id', editForm.id);
  fd.append('title', editForm.title);
  if (editForm.classification) fd.append('classification', editForm.classification);
  (editForm.label || []).forEach(v => { if (v) fd.append('label', v); });
  fd.append('recruit_types', JSON.stringify(editForm.recruit_types || []));
  if (userStore.user_id) fd.append('user', userStore.user_id);
  if (editForm.status) {
    fd.append('status', editForm.status);
  } else if (!editDialog.isEdit) {
    fd.append('status', '1');
  }
  const optionalFields = ['location', 'jd_type', 'age', 'work_expe', 'education', 'responsibilities', 'requirements'];
  optionalFields.forEach(f => { if (editForm[f]) fd.append(f, editForm[f]); });
  if (editForm.salary_min !== undefined && editForm.salary_min !== null) fd.append('salary_min', editForm.salary_min);
  if (editForm.salary_max !== undefined && editForm.salary_max !== null) fd.append('salary_max', editForm.salary_max);
  if (editForm.skills && editForm.skills.length) fd.append('skills', JSON.stringify(editForm.skills));
  return fd;
};

const submitForm = () => {
  editFormRef.value?.validate().then(() => {
    const payload = buildPayload();
    if (editDialog.isEdit) {
      updateApi({ id: editForm.id }, payload)
        .then(() => { editDialog.visible = false; loadRows(); })
        .catch((err) => { message.error(err.msg || '操作失败'); });
    } else {
      listUserCompanyApi({ userId: userStore.user_id }).then(res => {
        if (res.data && res.data.length > 0) {
          payload.append('company', res.data[0].id);
          createApi(payload)
            .then(() => { editDialog.visible = false; loadRows(); })
            .catch((err) => { message.error(err.msg || '操作失败'); });
        } else {
          message.warn('请完善公司资料');
        }
      }).catch(() => {});
    }
  }).catch(() => {});
};
</script>

<style scoped lang="less">
.head-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.filter-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px 14px;
  margin-bottom: 12px;
  background: #fafbfc;
  border: 1px solid #eef0f3;
  border-radius: 8px;
}

.filter-bar :deep(.ant-btn-primary),
.head-actions :deep(.ant-btn-primary) {
  background: #1772f6;
  border-color: #1772f6;
  box-shadow: none;
  &:hover { background: #0f63e0; border-color: #0f63e0; }
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0 24px;
}

:deep(.ant-btn) { border-radius: 6px; }
:deep(.ant-table-wrapper) { margin-top: 4px; }
:deep(.ant-table) {
  overflow: hidden;
  border-radius: 8px;
  color: #484848;
  font-size: 14px;
  a { color: #1772f6; }
}
:deep(.ant-table-thead > tr > th) {
  background: #fafbfc;
  color: #1a1a1a;
  font-weight: 600;
  border-bottom: 1px solid #eef0f3;
}
:deep(.ant-table-tbody > tr > td) { border-bottom: 1px solid #f2f4f7; }
:deep(.ant-table-tbody > tr:hover > td) { background: #f5f9ff; }
:deep(.ant-pagination-item-active) { border-color: #1772f6; }
:deep(.ant-pagination-item-active a) { color: #1772f6; }

.danger-link, :deep(.menu-danger) { color: #ff4d4f; }

.row-actions { display: inline-flex; align-items: center; white-space: nowrap; }
.more-action { white-space: nowrap; }
.resume-count { color: #1772f6; white-space: nowrap; }
.resume-count-empty { color: #1a1a1a; cursor: not-allowed; }
</style>