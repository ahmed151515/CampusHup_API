<script setup lang="ts">
import SideNavBar from './SideNavBar.vue'
import TopNavBar from './TopNavBar.vue'
</script>

<template>
  <div class="layout-wrapper">
    <SideNavBar />
    <div class="main-content">
      <TopNavBar />
      <main class="page-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<style scoped>
.layout-wrapper {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.page-content {
  flex: 1;
  padding: var(--spacing-xl);
  overflow-y: auto;
  background-color: var(--color-neutral-surface-variant);
}

@media (max-width: 768px) {
  .layout-wrapper {
    flex-direction: column;
  }
  
  .page-content {
    padding: var(--spacing-md);
  }
}
</style>
