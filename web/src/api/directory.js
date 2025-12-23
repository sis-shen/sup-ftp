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
  tree() {
    return request({
      url: '/api/dirs/tree',
      method: 'get'
    })
  },

  // 获取目录树（别名）
  getTree() {
    return this.tree()
  },

  // 列出目录内容
  list(dirId) {
    return request({
      url: `/api/dirs/list/${dirId}`,
      method: 'get'
    })
  },

  // 更新目录权限
  updatePermissions(dirId, permissions, isPublic) {
    return request({
      url: `/api/dirs/permissions/${dirId}`,
      method: 'put',
      data: {
        permissions,
        is_public: isPublic
      }
    })
  }
}
