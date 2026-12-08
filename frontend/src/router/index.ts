// 路由守卫：按环境区分前台与后台的登录和角色权限校验
import {createRouter, createWebHistory} from 'vue-router';
import root from './root';

import { ADMIN_USER_TOKEN, USER_TOKEN, USER_JD_ROLE } from '/@/store/constants'
import {useUserStore} from '/@/store';
import {message} from 'ant-design-vue';
import { detailApi as userInfoApi } from '/@/api/index/user';

// 路由权限白名单
const publicRouteNames = ['adminLogin', 'login', 'register', 'portal', 'portalHome', 'jdList', 'search', 'jdDetail', '403', '404']
// 前台登录地址
const portalLoginPath = '/zhaopin/login'
// 后台登录地址
const consoleLoginPath = '/adminLogin'


const atsRouter = createRouter({
  history: createWebHistory(),
  routes: root,
});

atsRouter.beforeEach(async (to, from, next) => {
  console.log(to, from)
  const accountStore = useUserStore()

  /** 后台路由 **/
  if (to.path.startsWith('/admin')) {
    if (localStorage.getItem(ADMIN_USER_TOKEN)) {
      if (to.path === consoleLoginPath) {
        next({ path: '/admin' })
      } else {
        next()
      }
    } else {
      if (publicRouteNames.includes(to.name as string)) {
        // 在免登录名单，直接进入
        next()
      } else {
        next({ path: consoleLoginPath, query: { redirect: to.fullPath } })
      }
    }
    // next()
  }

  /** 前台路由 **/
  if (to.path.startsWith('/zhaopin')) {
    if (localStorage.getItem(USER_TOKEN)) {
      if (to.path === portalLoginPath) {
        next({ path: '/' })
      } else {
        const employerRouteNames = ['myJdList', 'receivedResumeList', 'myCompanyView', 'hrResumeSearchView', 'interviewManageView', 'interviewerWorkspaceView', 'interviewRulesView']
        const candidateRouteNames = ['aiSearchJdView', 'myInterviewView']
        const requiresRoleGuard = employerRouteNames.includes(to.name as string) || candidateRouteNames.includes(to.name as string)
        if (requiresRoleGuard) {
          let role = accountStore.jd_role
          // 优先使用本地已保存的角色；刷新后 pinia 内存态丢失时先读 localStorage，
          // 没有再用 token 拉取用户信息（不能用 user_id，JobSeeker/User 主键会冲突）。
          if (role === undefined || role === null || role === '') {
            role = localStorage.getItem(USER_JD_ROLE) || ''
            if (role) {
              accountStore.jd_role = role
            }
          }
          if (role === undefined || role === null || role === '') {
            try {
              const res = await userInfoApi({})
              if (res && res.code === 0 && res.data) {
                role = res.data.jd_role
                accountStore.jd_role = role
                if (res.data.username) accountStore.user_name = res.data.username
                localStorage.setItem(USER_JD_ROLE, String(role || ''))
              }
            } catch (e) {
              // 恢复失败则后续按无权限处理
            }
          }
          const roleText = String(role ?? '')
          if (employerRouteNames.includes(to.name as string) && roleText !== '1') {
            message.warn('该页面仅企业用户可以访问')
            next({ name: 'portal' })
            return
          }
          if (candidateRouteNames.includes(to.name as string) && roleText === '1') {
            message.warn('该功能仅求职者可以使用')
            next({ name: 'portal' })
            return
          }
        }
        next()
      }
    } else {
      if (publicRouteNames.includes(to.name as string)) {
        // 在免登录名单，直接进入
        next()
      } else {
        next({ path: portalLoginPath, query: { redirect: to.fullPath } })
      }
    }
    // next()
  }

});

atsRouter.afterEach((_to) => {
  // 回到顶部
  document.getElementById("html")?.scrollTo(0, 0)
});

export default atsRouter;
