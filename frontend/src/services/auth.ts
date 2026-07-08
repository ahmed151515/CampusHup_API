import api from './api'

export const authService = {
  login(credentials: { college_id: string; password: string }) {
    return api.post('/accounts/auth/login/', credentials)
  },
  resetPassword(college_id: string) {
    return api.post('/accounts/auth/password-reset/', { college_id })
  },
  confirmResetPassword(data: any) {
    return api.post('/accounts/auth/password-reset/confirm/', data)
  }
}
