<script setup lang="ts">
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <header class="top-nav">
    <div class="nav-content">
      <div class="nav-left">
        <div class="search-bar disabled" title="Search is not yet available">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="search-icon"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
          <input type="text" placeholder="Search CampusHub... (Not available)" disabled />
        </div>
      </div>
      <div class="nav-right">
        <button class="btn-icon notification-btn disabled" aria-label="Notifications" title="Notifications are not yet available" disabled>
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path><path d="M13.73 21a2 2 0 0 1-3.46 0"></path></svg>
          <span class="notification-dot" style="background-color: var(--color-text-secondary);"></span>
        </button>
        <span class="role-badge">{{ authStore.userRole }}</span>
        <button @click="handleLogout" class="btn-logout">Logout</button>
      </div>
    </div>
  </header>
</template>

<style scoped>
.top-nav {
  height: 64px;
  background-color: var(--color-neutral-surface);
  border-bottom: 1px solid var(--color-divider);
  display: flex;
  align-items: center;
  padding: 0 var(--spacing-lg);
}

.nav-content {
  display: flex;
  justify-content: space-between;
  width: 100%;
}

.nav-left {
  display: flex;
  align-items: center;
}

.search-bar {
  display: flex;
  align-items: center;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  padding: 6px 12px;
  width: 300px;
}

.search-icon {
  color: var(--color-text-secondary);
  margin-right: 8px;
}

.search-bar input {
  border: none;
  background: transparent;
  width: 100%;
  font-family: var(--font-family-body);
  font-size: 14px;
  color: var(--color-text-primary);
}

.search-bar input:focus {
  outline: none;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.btn-icon {
  background: none;
  border: none;
  color: var(--color-text-secondary);
  cursor: pointer;
  padding: 8px;
  border-radius: var(--rounded-full);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  position: relative;
}

.btn-icon:hover {
  background-color: var(--color-neutral-surface-variant);
  color: var(--color-text-primary);
}

.notification-dot {
  position: absolute;
  top: 6px;
  right: 8px;
  width: 8px;
  height: 8px;
  background-color: var(--color-error);
  border-radius: 50%;
  border: 2px solid var(--color-neutral-surface);
}

.role-badge {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
  padding: 4px 12px;
  border-radius: var(--rounded-full);
  font-size: 14px;
  font-weight: 500;
}

.btn-logout {
  background: none;
  border: 1px solid var(--color-divider);
  padding: 6px 16px;
  border-radius: var(--rounded-md);
  font-family: var(--font-family-body);
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-logout:hover {
  background-color: var(--color-neutral-surface-variant);
  color: var(--color-text-primary);
  border-color: var(--color-text-secondary);
}
</style>
