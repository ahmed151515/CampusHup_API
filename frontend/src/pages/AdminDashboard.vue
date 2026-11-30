<script setup lang="ts">
import DashboardMetrics from '../components/admin/DashboardMetrics.vue'
</script>

<template>
  <div class="admin-dashboard">
    <header class="page-header">
      <h1 class="page-title">Admin Dashboard</h1>
      <p class="page-subtitle">Overview of CampusHub system state</p>
    </header>
    
    <DashboardMetrics />
    
    <div class="dashboard-content">
      <div class="card">
        <h3>Quick Actions</h3>
        <ul class="quick-links">
          <li><router-link to="/admin/students">Register New Student</router-link></li>
          <li><router-link to="/admin/faculty">Register New Faculty</router-link></li>
          <li><router-link to="/admin/courses">Add New Course</router-link></li>
        </ul>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-header {
  margin-bottom: var(--spacing-xl, 32px);
}

.page-title {
  margin: 0 0 8px 0;
  font-size: 2rem;
  color: var(--color-text-primary, #333);
}

.page-subtitle {
  margin: 0;
  color: var(--color-text-secondary, #666);
  font-size: 1.1rem;
}

.dashboard-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--spacing-lg, 24px);
}

.card {
  background: var(--color-neutral-bg, #fff);
  padding: 24px;
  border-radius: var(--rounded-lg, 8px);
  border: 1px solid var(--color-divider, #eee);
}

.card h3 {
  margin-top: 0;
  color: var(--color-text-primary, #333);
}

.quick-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.quick-links a {
  display: block;
  padding: 12px;
  background: var(--color-neutral-surface-variant, #f9f9f9);
  border-radius: var(--rounded-md, 6px);
  color: var(--color-primary, #0056b3);
  text-decoration: none;
  font-weight: 500;
  transition: background 0.2s;
}

.quick-links a:hover {
  background: var(--color-primary-light, #e6f0fa);
}
</style>
