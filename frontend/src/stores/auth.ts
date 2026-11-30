import { defineStore } from 'pinia'
import { apiV1AccountsAuthLoginCreate } from '../api/auth/auth'
import { jwtDecode } from 'jwt-decode'

interface AuthState {
  token: string | null
  userRole: 'admin' | 'faculty' | 'student' | null
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: localStorage.getItem('token') || null,
    userRole: null
  }),
  getters: {
    isAuthenticated: (state) => !!state.token
  },
  actions: {
    async login(credentials: { college_id: string; password: string }) {
      try {
        const response = await apiV1AccountsAuthLoginCreate({
          college_id: credentials.college_id,
          password: credentials.password
        })
        const token = (response?.data as any)?.access || (response?.data as any)?.token
        this.token = token
        localStorage.setItem('token', token)
        this.extractRole()
        return true
      } catch (error) {
        throw error
      }
    },
    logout() {
      this.token = null
      this.userRole = null
      localStorage.removeItem('token')
    },
    extractRole() {
      if (this.token) {
        try {
          // If using our mock token structure
          if (this.token.startsWith('mock.')) {
             const payload = JSON.parse(atob(this.token.split('.')[1]))
             this.userRole = payload.role
             return
          }
          const decoded: any = jwtDecode(this.token)
          let rawRole = decoded.role || decoded.userRole || 'student'
          // Normalize to match 'admin' | 'faculty' | 'student'
          this.userRole = rawRole.toLowerCase()
        } catch (e) {
          this.userRole = null
        }
      }
    },
    checkSession() {
      if (this.token) {
        try {
          if (this.token.startsWith('mock.')) {
             this.extractRole()
             return
          }
          const decoded: any = jwtDecode(this.token)
          if (decoded.exp * 1000 < Date.now()) {
            this.logout()
          } else {
            this.extractRole()
          }
        } catch (e) {
          this.logout()
        }
      }
    }
  }
})
