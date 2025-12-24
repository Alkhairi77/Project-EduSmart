import axios from 'axios'

// Create axios instance dengan base configuration
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Request interceptor - menambahkan token ke setiap request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor - handle token refresh dan error
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    
    // Jika error 401 dan belum mencoba refresh token
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      const refreshToken = localStorage.getItem('refresh')
      if (refreshToken) {
        try {
          const response = await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/'}auth/token/refresh/`, {
            refresh: refreshToken
          })
          
          const { access } = response.data
          localStorage.setItem('token', access)
          
          // Retry original request dengan token baru
          originalRequest.headers.Authorization = `Bearer ${access}`
          return api(originalRequest)
        } catch (refreshError) {
          // Refresh token juga gagal, logout user
          localStorage.removeItem('token')
          localStorage.removeItem('refresh')
          window.location.href = '/login'
        }
      }
    }
    
    return Promise.reject(error)
  }
)

export default api

// Helper function untuk handle error response
export const handleApiError = (error) => {
  if (error.response) {
    // Server merespon dengan status error
    const { status, data } = error.response
    
    switch (status) {
      case 400:
        return data.message || data.error || 'Data tidak valid'
      case 401:
        return 'Sesi telah berakhir, silakan login kembali'
      case 403:
        return 'Anda tidak memiliki izin untuk melakukan aksi ini'
      case 404:
        return 'Data tidak ditemukan'
      case 500:
        return 'Terjadi kesalahan pada server'
      default:
        return data.message || data.error || 'Terjadi kesalahan'
    }
  } else if (error.request) {
    // Request dibuat tapi tidak ada response
    return 'Tidak dapat terhubung ke server'
  } else {
    // Error lain
    return error.message || 'Terjadi kesalahan'
  }
}