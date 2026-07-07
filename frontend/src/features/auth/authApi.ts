import { apiClient } from '@/lib/apiClient';
import type {
  LoginRequest,
  LoginResponse,
  MeResponse,
  PasswordResetRequestPayload,
  PasswordResetConfirmPayload,
} from './types';

export async function loginUser(payload: LoginRequest): Promise<LoginResponse> {
  const response = await apiClient.post<LoginResponse>('/api/v1/accounts/auth/login/', payload);
  return response.data;
}

export async function fetchCurrentUser(): Promise<MeResponse> {
  const response = await apiClient.get<MeResponse>('/api/v1/accounts/me/');
  return response.data;
}

export async function requestPasswordReset(payload: PasswordResetRequestPayload): Promise<{ detail: string }> {
  const response = await apiClient.post<{ detail: string }>('/api/v1/accounts/auth/password-reset/', payload);
  return response.data;
}

export async function confirmPasswordReset(payload: PasswordResetConfirmPayload): Promise<{ detail: string }> {
  const response = await apiClient.post<{ detail: string }>('/api/v1/accounts/auth/password-reset/confirm/', payload);
  return response.data;
}
