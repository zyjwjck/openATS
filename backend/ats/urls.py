from django.urls import path

from ats import views

app_name = 'ats'

FULL_ACTIONS = ('list', 'detail', 'create', 'update', 'delete')
BASIC_ACTIONS = ('list', 'create', 'update', 'delete')
ACTION_TO_VIEW = {
    'list': 'list_api',
    'detail': 'detail',
    'create': 'create',
    'update': 'update',
    'delete': 'delete',
}


def build_crud(prefix, module, actions=FULL_ACTIONS):
    """按动作表批量生成路由，避免逐行重复声明结构相同的 path。"""
    return [path(f'{prefix}/{action}', getattr(module, ACTION_TO_VIEW[action])) for action in actions]


admin_patterns = [
    path('admin/dashboard/count', views.admin.dashboard.dashboard_count),
    path('admin/dashboard/sysInfo', views.admin.dashboard.dashboard_sys_info),
    *build_crud('admin/submit', views.admin.submit),
    *build_crud('admin/resume', views.admin.resume),
    *build_crud('admin/company', views.admin.company),
    path('admin/company/official_url', views.admin.company.get_official_url),
    path('admin/company/official_url/save', views.admin.company.save_official_url),
    path('admin/company/logo/upload', views.admin.company.upload_logo),
    *build_crud('admin/jd', views.admin.jd),
    path('admin/jd/update_status', views.admin.jd.update_status),
    path('admin/jd/hrList', views.admin.jd.hr_list),
    *build_crud('admin/classification', views.admin.classification, BASIC_ACTIONS),
    *build_crud('admin/label', views.admin.label, BASIC_ACTIONS),
    *build_crud('admin/banner', views.admin.banner, BASIC_ACTIONS),
    *build_crud('admin/haibao', views.admin.haibao, BASIC_ACTIONS),
    *build_crud('admin/system_notice', views.admin.system_notice, BASIC_ACTIONS),
    *build_crud('admin/prompt_config', views.admin.prompt_config),
    *build_crud('admin/model_config', views.admin.model_config, BASIC_ACTIONS),
    *build_crud('admin/loginLog', views.admin.loginLog, BASIC_ACTIONS),
    path('admin/opLog/list', views.admin.opLog.list_api),
    path('admin/errorLog/list', views.admin.errorLog.list_api),
    *build_crud('admin/usermanage', views.admin.usermanage, BASIC_ACTIONS),
    *build_crud('admin/job_seeker', views.admin.job_seeker, BASIC_ACTIONS),
    path('admin/usermanage/updatePwd', views.admin.usermanage.updatePwd),
    path('admin/usermanage/resetPwd', views.admin.usermanage.admin_reset_pwd),
    # 面试流转规则配置（后台）
    path('admin/interview/transition/list', views.index.interview.transition_list_api),
    path('admin/interview/transition/create', views.index.interview.transition_create_api),
    path('admin/interview/transition/update', views.index.interview.transition_update_api),
    path('admin/interview/transition/delete', views.index.interview.transition_delete_api),
    path('admin/interview/transition/applyTemplate', views.index.interview.transition_apply_template_api),
    path('admin/usermanage/info', views.admin.usermanage.info),
    path('admin/adminLogin', views.admin.usermanage.admin_login),
]

frontend_patterns = [
    path('index/haibao/list', views.index.haibao.list_api),
    path('index/classification/list', views.index.classification.list_api),
    path('index/label/list', views.index.label.list_api),
    path('index/submit/update_status', views.index.submit.update_status),
    path('index/submit/batch_update_status', views.index.submit.batch_update_status),
    path('index/resume/update_label', views.index.resume.update_label),
    path('index/recruit_type/list', views.index.recruit_type.list_api),
    path('index/user/login', views.index.account_api.login),
    path('index/user/register', views.index.account_api.register),
    path('index/user/info', views.index.account_api.info),
    path('index/user/update', views.index.account_api.update),
    path('index/user/updatePwd', views.index.account_api.updatePwd),
    path('index/system_notice/list_api', views.index.system_notice.list_api),
    *build_crud('index/jd', views.index.jd),
    path('index/jd/similar', views.index.jd.similar_jds),
    path('index/jd/list_user_jd', views.index.jd.list_user_jd_api),
    path('index/jd/update_status', views.index.jd.update_status),
    path('index/jd/increaseBlockCount', views.index.jd.increaseBlockCount),
    path('index/jd/blockJd', views.index.jd.blockJd),
    path('index/jd/unblockJd', views.index.jd.unblockJd),
    path('index/jd/getBlockedJdList', views.index.jd.getBlockedJdList),
    path('index/jd/addFavoriteUser', views.index.jd.addFavoriteUser),
    path('index/jd/removeFavoriteUser', views.index.jd.removeFavoriteUser),
    path('index/jd/getFavoriteJdList', views.index.jd.getFavoriteJdList),
    path('index/jd/increaseRecommendCount', views.index.jd.increaseRecommendCount),
    *build_crud('index/communication', views.index.communication, ('list', 'create')),
    path('index/communication/listByCompany', views.index.communication.list_by_company),
    path('index/communication/listByUser', views.index.communication.list_by_user),
    *build_crud('index/chatTemplate', views.index.chat_template, BASIC_ACTIONS),
    *build_crud('index/resume', views.index.resume, ('detail', 'create', 'update')),
    path('index/resume/quality_result', views.index.resume.quality_result),
    path('index/resume/reevaluate', views.index.resume.reevaluate),
    path('index/submit/create', views.index.submit.create),
    path('index/submit/list_user_submit_api', views.index.submit.list_user_submit_api),
    path('index/submit/list_received_resume_api', views.index.submit.list_received_resume_api),
    path('index/submit/toggle_favorite', views.index.submit.toggle_favorite),
    path('index/submit/match_result', views.index.submit.match_result),
    path('index/submit/rematch', views.index.submit.rematch),
    path('index/aiSearchJd/trigger', views.index.ai_search_jd.trigger),
    path('index/aiSearchJd/detail', views.index.ai_search_jd.task_detail),
    path('index/aiSearchJd/eligibility', views.index.ai_search_jd.check_eligibility),
    path('index/resumeSearch/search', views.index.resume_search.search),
    path('index/resumeSearch/options', views.index.resume_search.options),
    *build_crud('index/company', views.index.organization_api, BASIC_ACTIONS),
    path('index/company/detail', views.index.organization_api.detail_api),
    path('index/company/official_url', views.index.organization_api.official_url),
    path('index/company/list_user_company_api', views.index.organization_api.list_user_company_api),
    # 面试流程 - HR / 面试官 / 候选人
    path('index/interview/create_round', views.index.interview.create_round_api),
    path('index/interview/advance', views.index.interview.advance_api),
    path('index/interview/list_by_submit', views.index.interview.list_by_submit_api),
    path('index/interview/update_round', views.index.interview.update_round_api),
    path('index/interview/cancel_round', views.index.interview.cancel_round_api),
    path('index/interview/list_company_rounds', views.index.interview.list_company_rounds_api),
    path('index/interview/timeline', views.index.interview.timeline_api),
    path('index/interview/my_pending', views.index.interview.my_pending_api),
    path('index/interview/interviewer_list', views.index.interview.interviewer_list_api),
    path('index/interview/submit_result', views.index.interview.submit_result_api),
    path('index/interview/respond', views.index.interview.respond_api),
    path('index/interview/my_status', views.index.interview.my_status_api),
]

urlpatterns = admin_patterns + frontend_patterns
