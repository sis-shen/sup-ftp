import request from '../utils/request'

export const userAPI = {
  // 获取用户信息
  getInfo() {
    return request({
      url: '/api/user/info',
      method: 'get'
    })
  },

  // 更新用户信息
  update(data) {
    return request({
      url: '/api/user/update',
      method: 'put',
      data
    })
  },

  // 获取存储空间信息
  getStorage() {
    return request({
      url: '/api/user/storage',
      method: 'get'
    })
  }
}
