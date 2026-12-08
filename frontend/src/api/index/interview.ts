import { get, post } from '/@/utils/http/axios';

const enum URL {
  createRound = '/ats/index/interview/create_round',
  advance = '/ats/index/interview/advance',
  updateRound = '/ats/index/interview/update_round',
  cancelRound = '/ats/index/interview/cancel_round',
  listBySubmit = '/ats/index/interview/list_by_submit',
  listCompanyRounds = '/ats/index/interview/list_company_rounds',
  timeline = '/ats/index/interview/timeline',
  myPending = '/ats/index/interview/my_pending',
  interviewerList = '/ats/index/interview/interviewer_list',
  submitResult = '/ats/index/interview/submit_result',
  respond = '/ats/index/interview/respond',
  myStatus = '/ats/index/interview/my_status',
  transitionList = '/ats/admin/interview/transition/list',
  transitionCreate = '/ats/admin/interview/transition/create',
  transitionUpdate = '/ats/admin/interview/transition/update',
  transitionDelete = '/ats/admin/interview/transition/delete',
  transitionApplyTemplate = '/ats/admin/interview/transition/applyTemplate',
}

// HR 侧
const createRoundApi = async (data: any) => post<any>({ url: URL.createRound, params: {}, data, headers: {} });
const advanceApi = async (data: any) => post<any>({ url: URL.advance, params: {}, data, headers: {} });
const updateRoundApi = async (data: any) => post<any>({ url: URL.updateRound, params: {}, data, headers: {} });
const cancelRoundApi = async (data: any) => post<any>({ url: URL.cancelRound, params: {}, data, headers: {} });
const listBySubmitApi = async (params: any) => get<any>({ url: URL.listBySubmit, params, data: {}, headers: {} });
const listCompanyRoundsApi = async (params: any) => get<any>({ url: URL.listCompanyRounds, params, data: {}, headers: {} });
const timelineApi = async (params: any) => get<any>({ url: URL.timeline, params, data: {}, headers: {} });

// 面试官侧
const myPendingApi = async (params: any) => get<any>({ url: URL.myPending, params, data: {}, headers: {} });
const interviewerListApi = async (params: any) => get<any>({ url: URL.interviewerList, params, data: {}, headers: {} });
const submitResultApi = async (data: any) => post<any>({ url: URL.submitResult, params: {}, data, headers: {} });

// 候选人侧
const respondApi = async (data: any) => post<any>({ url: URL.respond, params: {}, data, headers: {} });
const myStatusApi = async (params: any) => get<any>({ url: URL.myStatus, params, data: {}, headers: {} });

// 后台规则配置
const transitionListApi = async (params: any) => get<any>({ url: URL.transitionList, params, data: {}, headers: {} });
const transitionCreateApi = async (data: any) => post<any>({ url: URL.transitionCreate, params: {}, data, headers: {} });
const transitionUpdateApi = async (params: any, data: any) => post<any>({ url: URL.transitionUpdate, params, data, headers: {} });
const transitionDeleteApi = async (params: any) => post<any>({ url: URL.transitionDelete, params, data: {}, headers: {} });
const transitionApplyTemplateApi = async (data: any) => post<any>({ url: URL.transitionApplyTemplate, params: {}, data, headers: {} });

export {
  createRoundApi, advanceApi, updateRoundApi, cancelRoundApi, listBySubmitApi, listCompanyRoundsApi, timelineApi,
  myPendingApi, interviewerListApi, submitResultApi,
  respondApi, myStatusApi,
  transitionListApi, transitionCreateApi, transitionUpdateApi, transitionDeleteApi, transitionApplyTemplateApi,
};
