import request from '../utils/request'

export const logAPI = {
  // 查询日志
  query(params) {
    return request({
      url: '/api/logs/query',
      method: 'get',
      params
    })
  },

  // 导出日志
  export(params) {
    return request({
      url: '/api/logs/export',
      method: 'get',
      params,
      responseType: 'blob'
    })
  },

  // 获取统计信息
  getStats() {
    return request({
      url: '/api/logs/stats',
      method: 'get'
    })
  }
}
