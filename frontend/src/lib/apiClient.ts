import axios from 'axios';
import { API_BASE_URL } from '@/config/env';
import { getAccessToken, getRefreshToken, saveTokens, clearTokens } from './authStorage';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = getAccessToken();
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

let isRefreshing = false;
let failedQueue: any[] = [];

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (!originalRequest) return Promise.reject(error);

    // Prevent infinite loop if refresh request itself fails
    if (originalRequest.url?.includes('/accounts/auth/refresh/')) {
      clearTokens();
      window.location.href = '/login';
      return Promise.reject(error);
    }

    // Skip retry/redirect for the login endpoint itself — avoids wiping
    // freshly-saved tokens if fetchCurrentUser() races with a stale 401.
    if (originalRequest.url?.includes('/accounts/auth/login/')) {
      return Promise.reject(error);
    }

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            return apiClient(originalRequest);
          })
          .catch((err) => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = getRefreshToken();
      if (!refreshToken) {
        isRefreshing = false;
        clearTokens();
        window.location.href = '/login';
        return Promise.reject(error);
      }

      try {
        const response = await axios.post(`${API_BASE_URL}/api/v1/accounts/auth/refresh/`, {
          refresh: refreshToken,
        });
        const { access } = response.data;
        saveTokens(access, refreshToken);
        isRefreshing = false;
        processQueue(null, access);
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        isRefreshing = false;
        processQueue(refreshError, null);
        clearTokens();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    const status = error.response?.status;
    if (status === 403) {
      import('@/app/router').then(({ router }) => {
        router.navigate('/403');
      }).catch(() => {
        window.location.href = '/403';
      });
    } else if (status === 404) {
      import('@/app/router').then(({ router }) => {
        router.navigate('/404');
      }).catch(() => {
        window.location.href = '/404';
      });
    } else if (status >= 500) {
      if (!originalRequest.headers?.['X-Skip-Error-Route']) {
        import('@/app/router').then(({ router }) => {
          router.navigate('/500');
        }).catch(() => {
          window.location.href = '/500';
        });
      }
    }

    return Promise.reject(error);
  }
);
