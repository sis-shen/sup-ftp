import { defineStore } from 'pinia'
import { authAPI } from '../api/auth'
import { ElMessage } from 'element-plus'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null')
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    username: (state) => state.user?.username || ''
  },

  actions: {
    // 登录
    async login(loginForm) {
      try {
        const response = await authAPI.login(loginForm)
        this.token = response.token
        this.user = response.user

        // 保存到localStorage
        localStorage.setItem('token', response.token)
        localStorage.setItem('user', JSON.stringify(response.user))

        ElMessage.success('登录成功')
        return true
      } catch (error) {
        console.error('Login error:', error)
        return false
      }
    },

    // 注册
    async register(registerForm) {
      try {
        await authAPI.register(registerForm)
        ElMessage.success('注册成功，请登录')
        return true
      } catch (error) {
        console.error('Register error:', error)
        return false
      }
    },

    // 登出
    async logout() {
      try {
        await authAPI.logout()
      } catch (error) {
        console.error('Logout error:', error)
      } finally {
        this.token = ''
        this.user = null
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        ElMessage.success('已登出')
      }
    },

    // 修改密码
    async changePassword(passwordForm) {
      try {
        await authAPI.changePassword(passwordForm)
        ElMessage.success('密码修改成功，请重新登录')
        this.logout()
        return true
      } catch (error) {
        console.error('Change password error:', error)
        return false
      }
    }
  }
})
