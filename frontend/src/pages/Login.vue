<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()
const college_id = ref('')
const password = ref('')
const errorMsg = ref('')
const loading = ref(false)

const handleLogin = async () => {
  try {
    loading.value = true
    errorMsg.value = ''
    await authStore.login({ college_id: college_id.value, password: password.value })
    // Let router guards handle the dashboard redirect
    router.push('/')
  } catch (error) {
    errorMsg.value = 'Invalid College ID or password.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <h1 class="login-title">CampusHub</h1>
      <p class="login-subtitle">Sign in to your account</p>
      
      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <label>College ID</label>
          <input v-model="college_id" type="text" required placeholder="Enter your College ID" />
        </div>
        
        <div class="form-group">
          <label>Password</label>
          <input v-model="password" type="password" required />
        </div>
        
        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        
        <button type="submit" class="btn-primary" :disabled="loading">
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>
      
      <div class="login-footer">
        <router-link to="/reset-password">Forgot password?</router-link>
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
  font-size: 28px;
}

.login-subtitle {
  color: var(--color-text-secondary);
  text-align: center;
  margin-bottom: var(--spacing-lg);
  font-size: 16px;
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
}

.btn-primary:hover:not(:disabled) {
  background-color: var(--color-primary-dark);
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.login-footer {
  margin-top: var(--spacing-lg);
  text-align: center;
  font-size: 14px;
}
</style>
