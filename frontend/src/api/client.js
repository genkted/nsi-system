import axios from 'axios'

const client = axios.create({ baseURL: '/api' })

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('nsi_token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('nsi_token')
      localStorage.removeItem('nsi_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)

export function unwrap(response) {
  const data = response.data
  return Array.isArray(data) ? data : data.results ?? data
}

export function errorMessage(error) {
  const data = error?.response?.data
  if (!data) return error?.message ?? 'Ошибка запроса'
  if (typeof data === 'string') return data
  if (data.detail) return data.detail
  const parts = []
  for (const [key, value] of Object.entries(data)) {
    if (typeof value === 'string') parts.push(value)
    else if (Array.isArray(value)) parts.push(`${key}: ${value.join(', ')}`)
    else if (value && typeof value === 'object') {
      parts.push(`${key}: ${Object.values(value).flat().join(', ')}`)
    }
  }
  return parts.join('; ') || 'Ошибка запроса'
}

export default client
