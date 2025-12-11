import request from '../utils/request'

export const authAPI = {
  // 用户注册
  register(data) {
    return request({
      url: '/api/auth/register',
      method: 'post',
      data
    })
  },

  // 用户登录
  login(data) {
    return request({
      url: '/api/auth/login',
      method: 'post',
      data
    })
  },

  // 用户登出
  logout() {
    return request({
      url: '/api/auth/logout',
      method: 'post'
    })
  },

  // 修改密码
  changePassword(data) {
    return request({
      url: '/api/auth/change-password',
      method: 'put',
      data
    })
  },

  // 刷新token
  refresh() {
    return request({
      url: '/api/auth/refresh',
      method: 'post'
    })
  }
}
