import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authService } from '../services/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const loading = ref(false)

  // Computed properties
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const isStudent = computed(() => user.value?.user_type === 'student')
  const isAdmin = computed(() => user.value?.user_type === 'admin')

  // Actions
  const login = async (credentials) => {
    loading.value = true
    try {
      const result = await authService.login(credentials)
      
      if (result.success) {
        const { access, refresh, user: userData } = result.data
        
        token.value = access
        user.value = userData
        
        localStorage.setItem('token', access)
        localStorage.setItem('refresh', refresh)
        
        return { success: true }
      } else {
        return { success: false, message: result.error }
      }
    } catch (error) {
      console.error('Login error:', error)
      return { 
        success: false, 
        message: 'Terjadi kesalahan saat login'
      }
    } finally {
      loading.value = false
    }
  }

  const logout = async () => {
    const refreshToken = localStorage.getItem('refresh')
    
    // Logout di server (optional, jika gagal tidak masalah)
    if (refreshToken) {
      try {
        await authService.logout(refreshToken)
      } catch (error) {
        console.log('Logout error (ignored):', error)
      }
    }
    
    // Clear local data
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refresh')
  }

  const fetchUser = async () => {
    if (!token.value) {
      console.log('❌ No token, cannot fetch user')
      return
    }

    try {
      console.log('🔄 Fetching user profile...')
      const result = await authService.getProfile()
      if (result.success) {
        user.value = result.data
        console.log('✅ User fetched successfully:', result.data)
      } else {
        console.error('❌ Fetch user error:', result.error)
        logout()
      }
    } catch (error) {
      console.error('💥 Fetch user exception:', error)
      logout()
    }
  }

  const refreshTokens = async () => {
    const refresh = localStorage.getItem('refresh')
    if (!refresh) return false

    try {
      const result = await authService.refreshToken(refresh)
      if (result.success) {
        const { access } = result.data
        token.value = access
        localStorage.setItem('token', access)
        return true
      } else {
        logout()
        return false
      }
    } catch (error) {
      console.error('Refresh token error:', error)
      logout()
      return false
    }
  }

  // Initialize user if token exists
  if (token.value && !user.value) {
    console.log('🔄 Auto-fetching user on store init')
    fetchUser()
  }

  return {
    user,
    token,
    loading,
    isAuthenticated,
    isStudent,
    isAdmin,
    login,
    logout,
    fetchUser,
    refreshToken: refreshTokens
  }
})
