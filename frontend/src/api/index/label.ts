import { createListRequest as buildList } from '/@/api/shared'

const getLabels = buildList('/ats/index/label/list')

export { getLabels as listApi }