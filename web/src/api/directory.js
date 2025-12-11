import request from '../utils/request'

export const directoryAPI = {
  // 创建目录
  create(data) {
    return request({
      url: '/api/dirs/create',
      method: 'post',
      data
    })
  },

  // 删除目录
  delete(dirId) {
    return request({
      url: '/api/dirs/delete',
      method: 'delete',
      data: { dir_id: dirId }
    })
  },

  // 获取目录树
  getTree() {
    return request({
      url: '/api/dirs/tree',
      method: 'get'
    })
  },

  // 列出目录内容
  list(dirId) {
    return request({
      url: `/api/dirs/list/${dirId}`,
      method: 'get'
    })
  }
}
