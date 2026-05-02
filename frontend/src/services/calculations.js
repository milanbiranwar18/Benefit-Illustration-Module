import api from './api'

export const calculationService = {
  async calculate(payload) {
    const { data } = await api.post('/calculate/', payload)
    return data
  },

  async listIllustrations() {
    const { data } = await api.get('/illustrations/')
    return data
  },

  async getIllustration(id) {
    const { data } = await api.get(`/illustrations/${id}/`)
    return data
  },
}
