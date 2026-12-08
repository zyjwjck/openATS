// 管理后台路由（从主路由表按业务域拆分）
export const adminRoutes = [
  {
    path: '/adminLogin',
    name: 'adminLogin',
    component: () => import('/@/views/admin/admin-login.vue'),
  },
  {
    path: '/admin',
    name: 'admin',
    redirect: '/admin/dashboard',
    component: () => import('/@/views/admin/main.vue'),
    children: [
      { path: 'dashboard', name: 'dashboard', component: () => import('/@/views/admin/dashboard.vue') },
      { path: 'jdlist', name: 'adminJdList', component: () => import('/@/views/admin/jd-list.vue') },
      { path: 'companyManage', name: 'companyManage', component: () => import('/@/views/admin/company-manage.vue') },
      { path: 'resume', name: 'resume', component: () => import('/@/views/admin/resume.vue') },
      { path: 'usermanage', name: 'usermanage', component: () => import('/@/views/admin/usermanage.vue') },
      { path: 'promptConfig', name: 'promptConfig', component: () => import('/@/views/admin/prompt-config.vue') },
      { path: 'modelConfig', name: 'modelConfig', component: () => import('/@/views/admin/model-config.vue') },
      { path: 'labelManage', name: 'labelManage', component: () => import('/@/views/admin/label-manage.vue') },
      { path: 'haibao', name: 'haibao', component: () => import('/@/views/admin/haibao.vue') },
      { path: 'system_notice', name: 'system_notice', component: () => import('/@/views/admin/system_notice.vue') },
      { path: 'sysLog', name: 'sysLog', component: () => import('/@/views/admin/sys-log.vue') },
      { path: 'sysInfo', name: 'sysInfo', component: () => import('/@/views/admin/sys-info.vue') },
      { path: 'interviewRules', name: 'interviewRulesView', component: () => import('/@/views/admin/interview-rules.vue') },
    ]
  }
]
