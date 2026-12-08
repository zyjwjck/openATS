// 招聘门户与用户中心路由（从主路由表按业务域拆分）
// 业务模块为 /zhaopin 下的独立页面，userSetting/hrcenter 仅承载设置类页面
const standalone = () => ({
  component: () => import('/@/views/index/components/account-page.vue')
})

export const portalRoutes = [
  {
    path: '/',
    redirect: '/zhaopin'
  },
  {
    path: '/zhaopin',
    name: 'index',
    redirect: '/zhaopin/index',
    component: () => import('/@/views/index/index.vue'),
    children: [
      {
        path: 'login',
        name: 'login',
        component: () => import('/@/views/index/login.vue')
      },
      {
        path: 'register',
        name: 'register',
        component: () => import('/@/views/index/register.vue')
      },
      {
        path: '',
        name: 'portalHome',
        component: () => import('/@/views/index/portal.vue')
      },
      {
        path: 'index',
        name: 'portal',
        component: () => import('/@/views/index/portal.vue')
      },
      {
        path: 'jdList',
        name: 'jdList',
        component: () => import('/@/views/index/jd-list.vue')
      },
      {
        path: 'jdDetail',
        name: 'jdDetail',
        component: () => import('/@/views/index/jd-detail.vue')
      },
      {
        path: 'search',
        name: 'search',
        component: () => import('/@/views/index/search.vue')
      },
      {
        path: 'company/:id',
        name: 'companyDetail',
        component: () => import('/@/views/index/company-detail.vue')
      },

      // 求职者业务模块：独立页面，入口在顶部栏
      { path: 'aiJd', redirect: { name: 'aiSearchJdView' } },
      {
        path: 'aiSearchJd',
        ...standalone(),
        children: [{ path: '', name: 'aiSearchJdView', component: () => import('/@/views/index/user/ai-search-jd-view.vue') }]
      },
      {
        path: 'mySubmit',
        ...standalone(),
        children: [{ path: '', name: 'mySubmitView', component: () => import('/@/views/index/user/my-submit-view.vue') }]
      },
      {
        path: 'resume',
        ...standalone(),
        children: [{ path: '', name: 'resumeEditView', component: () => import('/@/views/index/user/resume-edit-view.vue') }]
      },
      {
        path: 'communication',
        ...standalone(),
        children: [{ path: '', name: 'userCommunicationView', component: () => import('/@/views/index/user/user-communication-view.vue') }]
      },
      {
        path: 'myInterview',
        ...standalone(),
        children: [{ path: '', name: 'myInterviewView', component: () => import('/@/views/index/user/my-interview-view.vue') }]
      },

      // HR 业务模块：独立页面，入口在顶部栏
      {
        path: 'hrCommunication',
        ...standalone(),
        children: [{ path: '', name: 'hrCommunicationView', component: () => import('/@/views/index/user/hr-communication-view.vue') }]
      },
      {
        path: 'hrResumeSearch',
        ...standalone(),
        children: [{ path: '', name: 'hrResumeSearchView', component: () => import('/@/views/index/user/hr-resume-search-view.vue') }]
      },
      {
        path: 'receivedResumes',
        ...standalone(),
        children: [{ path: '', name: 'receivedResumeList', component: () => import('/@/views/index/user/received-resume-list.vue') }]
      },
      {
        path: 'interviewManage',
        ...standalone(),
        children: [{ path: '', name: 'interviewManageView', component: () => import('/@/views/index/user/interview-manage-view.vue') }]
      },
      {
        path: 'interviewerWorkspace',
        ...standalone(),
        children: [{ path: '', name: 'interviewerWorkspaceView', component: () => import('/@/views/index/user/interviewer-workspace-view.vue') }]
      },
      {
        path: 'myJds',
        ...standalone(),
        children: [{ path: '', name: 'myJdList', component: () => import('/@/views/index/user/my-jd-list.vue') }]
      },
      {
        path: 'myCompany',
        ...standalone(),
        children: [{ path: '', name: 'myCompanyView', component: () => import('/@/views/index/user/my-company-view.vue') }]
      },

      // 设置中心：求职者与 HR 各自独立的左侧导航布局
      {
        path: 'userSetting',
        name: 'userSetting',
        redirect: '/zhaopin/userSetting/userInfoSetting',
        component: () => import('/@/views/index/user-setting.vue'),
        children: [
          {
            path: 'blockJdView',
            name: 'blockJdView',
            component: () => import('/@/views/index/user/block-jd-view.vue')
          },
          {
            path: 'favoriteJdView',
            name: 'favoriteJdView',
            component: () => import('/@/views/index/user/favorite-jd-view.vue')
          },
          {
            path: 'userInfoSetting',
            name: 'userInfoSetting',
            component: () => import('/@/views/index/user/user-info-view.vue')
          },
        ]
      },
      {
        path: 'hrcenter',
        name: 'hrcenter',
        redirect: '/zhaopin/hrcenter/userInfoEditView',
        component: () => import('/@/views/index/usercenter.vue'),
        children: [
          {
            path: 'userInfoEditView',
            name: 'hrUserInfoEditView',
            component: () => import('/@/views/index/user/user-info-view.vue')
          },
          {
            path: 'securityView',
            name: 'hrSecurityView',
            redirect: { name: 'hrUserInfoEditView' }
          },
          {
            path: 'pushView',
            name: 'hrPushView',
            component: () => import('/@/views/index/user/push-view.vue')
          },
        ]
      }
    ]
  }
]
