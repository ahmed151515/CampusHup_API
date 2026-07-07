import axios from 'axios';

export function resolveErrorRoute(status: number): string {
  if (status === 403) return '/403';
  if (status === 404) return '/404';
  if (status >= 500) return '/500';
  return '/500'; // Default fallback
}

export function getErrorDetail(error: unknown): string {
  if (axios.isAxiosError(error)) {
    return (
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'An unexpected network error occurred.'
    );
  }
  if (error instanceof Error) {
    return error.message;
  }
  return 'An unexpected error occurred.';
}
