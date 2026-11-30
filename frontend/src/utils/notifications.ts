import { ref } from 'vue'

export type ToastType = 'success' | 'error' | 'info'

export interface Toast {
  id: number
  message: string
  type: ToastType
}

const toasts = ref<Toast[]>([])
let nextId = 1

export const useNotifications = () => {
  const addToast = (message: string, type: ToastType = 'info', timeoutMs = 3000) => {
    const id = nextId++
    toasts.value.push({ id, message, type })
    
    setTimeout(() => {
      removeToast(id)
    }, timeoutMs)
  }

  const success = (message: string, timeoutMs = 3000) => addToast(message, 'success', timeoutMs)
  const error = (message: string, timeoutMs = 5000) => addToast(message, 'error', timeoutMs)
  const info = (message: string, timeoutMs = 3000) => addToast(message, 'info', timeoutMs)

  const removeToast = (id: number) => {
    toasts.value = toasts.value.filter(t => t.id !== id)
  }

  return {
    toasts,
    success,
    error,
    info,
    removeToast
  }
}
