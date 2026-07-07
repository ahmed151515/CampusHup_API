export interface LoginRequest {
  college_id: string;
  password: string;
}

export interface LoginResponse {
  access: string;
  refresh: string;
}

export interface MeResponse {
  college_id: string;
  first_name: string;
  last_name: string;
  email: string;
  role: 'student' | 'faculty' | 'admin';
  role_profile: unknown;
}

export interface PasswordResetRequestPayload {
  college_id: string;
}

export interface PasswordResetConfirmPayload {
  code: string;
  password: string;
}
