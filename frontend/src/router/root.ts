// 根路由表：聚合门户路由与后台路由，保持原有顺序
import { portalRoutes } from './routes/portal'
import { adminRoutes } from './routes/admin'

const routeTable = [...portalRoutes, ...adminRoutes]

export default routeTable
