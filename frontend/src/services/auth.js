import api from './api'
import axios from 'axios'

export const authService = {
  async register(payload) {
    const { data } = await axios.post('/api/v1/auth/register/', payload)
    _storeTokens(data.tokens)
    return data
  },

  async login(email, password) {
    const { data } = await axios.post('/api/v1/auth/login/', { email, password })
    _storeTokens(data.tokens)
    return data
  },

  async logout() {
    try {
      const refresh = localStorage.getItem('refresh_token')
      await api.post('/auth/logout/', { refresh })
    } finally {
      localStorage.clear()
    }
  },

  async getProfile() {
    const { data } = await api.get('/auth/profile/')
    return data.user
  },

  isAuthenticated() {
    return !!localStorage.getItem('access_token')
  },
}

function _storeTokens(tokens) {
  localStorage.setItem('access_token', tokens.access)
  localStorage.setItem('refresh_token', tokens.refresh)
}
