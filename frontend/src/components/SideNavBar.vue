<script setup lang="ts">
import { computed } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRoute } from 'vue-router'

const authStore = useAuthStore()
const route = useRoute()

const portalTitle = computed(() => {
  switch (authStore.userRole) {
    case 'admin': return 'Admin Panel'
    case 'faculty': return 'Faculty Portal'
    default: return 'Student Portal'
  }
})

// Dynamic navigation items based on role
const navItems = computed(() => {
  const role = authStore.userRole
  const items = []
  
  if (role === 'admin') {
    items.push({ name: 'Dashboard', path: '/admin/dashboard' })
    items.push({ name: 'Departments', path: '/admin/departments' })
    items.push({ name: 'Faculty', path: '/admin/faculty' })
    items.push({ name: 'Students', path: '/admin/students' })
    items.push({ name: 'Courses', path: '/admin/courses' })
    items.push({ name: 'Curriculum', path: '/admin/curriculum' })
  } else if (role === 'faculty') {
    items.push({ name: 'Dashboard', path: '/faculty/dashboard' })
    items.push({ name: 'My Courses', path: '/faculty/courses' })
    items.push({ name: 'Assignments', path: '/faculty/assignments' })
  } else {
    items.push({ name: 'Dashboard', path: '/' })
    items.push({ name: 'My Courses', path: '/student/courses' })
    items.push({ name: 'Assignments', path: '/student/assignments' })
  }
  
  return items
})
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      <h2 class="brand-title">CampusHub</h2>
      <p class="portal-title">{{ portalTitle }}</p>
    </div>
    
    <nav class="sidebar-nav">
      <router-link 
        v-for="item in navItems" 
        :key="item.path" 
        :to="item.path"
        class="nav-link"
        :class="{ 'active': item.path === '/' ? route.path === '/' : route.path.startsWith(item.path) }"
      >
        {{ item.name }}
      </router-link>
    </nav>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  height: 100vh;
  background-color: var(--color-neutral-bg);
  border-right: 1px solid var(--color-divider);
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: var(--spacing-xl) var(--spacing-lg) var(--spacing-md);
}

.brand-title {
  color: var(--color-primary);
  font-size: 24px;
  margin-bottom: var(--spacing-xs);
  margin-top: 0;
}

.portal-title {
  color: var(--color-text-secondary);
  font-size: 14px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin: 0;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  padding: 0 var(--spacing-md);
  gap: var(--spacing-xs);
  margin-top: var(--spacing-md);
}

.nav-link {
  padding: 12px 16px;
  color: var(--color-text-primary);
  font-weight: 500;
  border-radius: var(--rounded-md);
  transition: all 0.2s;
  text-decoration: none;
}

.nav-link:hover {
  background-color: var(--color-neutral-surface-variant);
}

.nav-link.active {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
}

@media (max-width: 768px) {
  .sidebar {
    width: 100%;
    height: auto;
    border-right: none;
    border-bottom: 1px solid var(--color-divider);
  }

  .sidebar-nav {
    flex-direction: row;
    flex-wrap: wrap;
    justify-content: center;
    padding-bottom: 16px;
  }
}
</style>
