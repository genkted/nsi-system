import { defineStore } from 'pinia'
import client from '../api/client'

function readUser() {
  try {
    return JSON.parse(localStorage.getItem('nsi_user') || 'null')
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('nsi_token') || '',
    user: readUser(),
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    isAdmin: (state) =>
      Boolean(state.user?.is_superuser) || Boolean(state.user?.role_codes?.includes('admin')),
    displayName: (state) => state.user?.full_name || state.user?.username || 'Гость',
  },
  actions: {
    async login(username, password) {
      const { data } = await client.post('/auth/login/', { username, password })
      this.token = data.token
      this.user = data.user
      localStorage.setItem('nsi_token', data.token)
      localStorage.setItem('nsi_user', JSON.stringify(data.user))
    },
    async fetchMe() {
      const { data } = await client.get('/auth/me/')
      this.user = data
      localStorage.setItem('nsi_user', JSON.stringify(data))
    },
    async logout() {
      try {
        await client.post('/auth/logout/')
      } catch {
        // токен мог уже истечь
      }
      this.token = ''
      this.user = null
      localStorage.removeItem('nsi_token')
      localStorage.removeItem('nsi_user')
    },
  },
})
