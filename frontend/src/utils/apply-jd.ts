import { message } from 'ant-design-vue'
import router from '/@/router'
import { createSubmitApi } from '/@/api/index/submit'
import { detailApi as jdDetailApi } from '/@/api/index/jd'
import { detailApi as resumeDetailApi } from '/@/api/index/resume'
import { useUserStore } from '/@/store'

/**
 * 统一投递入口：AI求职 / 岗位列表 / 岗位详情共用。
 * 投递记录创建后，后端会自动向对应岗位 HR 的会话写入一条「已发送简历」消息。
 */
export async function applyJd(job: any): Promise<boolean> {
  const userStore = useUserStore()
  if (!userStore.user_id || !userStore.user_token) {
    message.warn('请先登录')
    router.push({ name: 'login' })
    return false
  }

  const jdId = job?.jd || job?.id
  if (!jdId) {
    message.warn('该岗位信息不完整，无法投递')
    return false
  }

  try {
    const resumeRes = await resumeDetailApi({ user: userStore.user_id })
    const resumeId = resumeRes?.data?.id
    if (!resumeId) {
      message.warn('未找到简历，请先完善简历')
      router.push({ name: 'resumeEditView' })
      return false
    }

    let companyId = job?.company
    if (!companyId) {
      const jdRes = await jdDetailApi({ id: jdId })
      companyId = jdRes?.data?.company
    }
    if (!companyId) {
      message.warn('该岗位未关联公司，无法投递')
      return false
    }

    await createSubmitApi({
      user: userStore.user_id,
      company: companyId,
      resume: resumeId,
      jd: jdId,
    })
    message.success('投递成功，已通知岗位HR')
    return true
  } catch (err: any) {
    message.error(err?.msg || '投递失败，请稍后重试')
    return false
  }
}
