<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useApiV1AccountsAuthPasswordResetConfirmCreate } from '../api/auth/auth'

const route = useRoute()
const code = ref('')

const password = ref('')
const confirmPassword = ref('')
const message = ref('')
const errorMsg = ref('')
const isLoading = ref(false)

const { mutateAsync: confirmResetPassword } = useApiV1AccountsAuthPasswordResetConfirmCreate()

onMounted(() => {
  if (route.query.code) {
    code.value = route.query.code as string
  }
})

const handleSubmit = async () => {
  if (password.value !== confirmPassword.value) {
    errorMsg.value = 'Passwords do not match'
    return
  }
  
  errorMsg.value = ''
  isLoading.value = true
  
  try {
    await confirmResetPassword({
      data: {
        code: code.value,
        password: password.value,
        password_confirm: confirmPassword.value
      } as any
    })
    message.value = 'Your password has been successfully reset.'
  } catch (err: any) {
    errorMsg.value = err.response?.data?.detail || 'An error occurred. Please try again or request a new link.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <h1 class="login-title">Create New Password</h1>
      <p class="login-subtitle">Please enter your new password below</p>
      
      <form v-if="!message" @submit.prevent="handleSubmit" class="login-form">
        <div class="form-group">
          <label>New Password</label>
          <input v-model="password" type="password" required />
        </div>
        
        <div class="form-group">
          <label>Confirm New Password</label>
          <input v-model="confirmPassword" type="password" required />
        </div>
        
        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        
        <button type="submit" class="btn-primary">Reset Password</button>
      </form>
      
      <div v-else class="success-msg">
        <p>{{ message }}</p>
        <router-link to="/login" class="btn-primary" style="display: block; text-decoration: none; margin-top: 16px;">
          Go to Sign In
        </router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: var(--color-neutral-bg);
}

.login-card {
  background-color: var(--color-neutral-surface);
  padding: var(--spacing-xl);
  border-radius: var(--rounded-lg);
  box-shadow: var(--shadow-modal);
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--color-divider);
}

.login-title {
  color: var(--color-primary);
  text-align: center;
  margin-bottom: var(--spacing-xs);
  font-size: 24px;
}

.login-subtitle {
  color: var(--color-text-secondary);
  text-align: center;
  margin-bottom: var(--spacing-lg);
  font-size: 15px;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.form-group label {
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-primary);
}

.form-group input {
  padding: 10px 12px;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-family: var(--font-family-body);
}

.form-group input:focus {
  outline: none;
  border-color: var(--color-primary);
}

.error-msg {
  color: var(--color-error);
  font-size: 14px;
  text-align: center;
}

.btn-primary {
  background-color: var(--color-primary);
  color: var(--color-neutral-surface);
  border: none;
  padding: 12px 24px;
  border-radius: var(--rounded-md);
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.2s;
  margin-top: var(--spacing-sm);
  font-family: var(--font-family-body);
  font-size: 16px;
  text-align: center;
}

.btn-primary:hover {
  background-color: var(--color-primary-dark);
}

.success-msg {
  color: var(--color-success);
  text-align: center;
  font-weight: 500;
  padding: var(--spacing-md) 0;
}
</style>
