import axios from 'axios'
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api' })
api.interceptors.request.use(config => {
  const token = localStorage.getItem('ajaia_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
api.interceptors.response.use(r => r, error => {
  if (error.response?.status === 401) {
    localStorage.removeItem('ajaia_token')
    localStorage.removeItem('ajaia_user')
    if (!location.pathname.startsWith('/login')) location.href = '/login'
  }
  return Promise.reject(error)
})
export default api
