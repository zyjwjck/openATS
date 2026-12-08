import { createCreateRequest as newLabel, createListRequest as fetchLabels, createRemoveRequest as removeLabel, createUpdateRequest as editLabel } from '/@/api/shared'

const LABEL_ADMIN = '/ats/admin/label'

const labelList = fetchLabels(`${LABEL_ADMIN}/list`)
const labelCreate = newLabel(`${LABEL_ADMIN}/create`)
const labelUpdate = editLabel(`${LABEL_ADMIN}/update`)
const labelDelete = removeLabel(`${LABEL_ADMIN}/delete`)

export { labelList as listApi, labelCreate as createApi, labelUpdate as updateApi, labelDelete as deleteApi }