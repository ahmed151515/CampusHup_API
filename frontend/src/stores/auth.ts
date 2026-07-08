import { defineStore } from 'pinia'
import { authService } from '../services/auth'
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
        const response = await authService.login(credentials)
        const token = response.data.access || response.data.token
        this.token = token
        localStorage.setItem('token', token)
        this.extractRole()
        return true
      } catch (error) {
        // Mock fallback for UI development if backend is not running
        if (import.meta.env.DEV) {
          console.warn('Backend unavailable or error occurred. Mocking successful login for development.')
          // Infer role from college_id for dev purposes: a=admin, f=faculty, default=student
          let inferredRole = 'student'
          if (credentials.college_id.startsWith('a')) inferredRole = 'admin'
          else if (credentials.college_id.startsWith('f')) inferredRole = 'faculty'
          
          const mockToken = btoa(JSON.stringify({ role: inferredRole, exp: Date.now() + 100000 }))
          this.token = 'mock.' + mockToken + '.token'
          localStorage.setItem('token', this.token)
          this.extractRole()
          return true
        }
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
