import { createListRequest as buildList } from '/@/api/shared'

const fetchClassifications = buildList('/ats/index/classification/list')

export { fetchClassifications as listApi }