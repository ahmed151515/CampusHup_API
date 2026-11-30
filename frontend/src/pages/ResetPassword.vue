<script setup lang="ts">
import { ref } from 'vue'
import { useApiV1AccountsAuthPasswordResetCreate } from '../api/auth/auth'

const college_id = ref('')
const message = ref('')
const errorMsg = ref('')
const isLoading = ref(false)

const { mutateAsync: resetPassword } = useApiV1AccountsAuthPasswordResetCreate()

const handleSubmit = async () => {
  errorMsg.value = ''
  isLoading.value = true
  try {
    await resetPassword({ data: { college_id: college_id.value } })
    message.value = 'If that College ID exists, we sent a password reset link to your registered email.'
  } catch (err: any) {
    errorMsg.value = err.response?.data?.detail || 'An error occurred. Please try again.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <h1 class="login-title">Reset Password</h1>
      <p class="login-subtitle">Enter your College ID to receive a reset link</p>
      
      <form v-if="!message" @submit.prevent="handleSubmit" class="login-form">
        <div class="form-group">
          <label>College ID</label>
          <input v-model="college_id" type="text" required placeholder="e.g. 123456" :disabled="isLoading" />
        </div>
        
        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        
        <button type="submit" class="btn-primary" :disabled="isLoading">
          {{ isLoading ? 'Sending...' : 'Send Reset Link' }}
        </button>
      </form>
      
      <div v-else class="success-msg">
        <p>{{ message }}</p>
      </div>
      
      <div class="login-footer">
        <router-link to="/login">Back to Sign In</router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Inheriting similar styles to Login for consistency */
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

.login-footer {
  margin-top: var(--spacing-lg);
  text-align: center;
  font-size: 14px;
}
</style>
