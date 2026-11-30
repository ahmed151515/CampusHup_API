<script setup lang="ts">
import CurriculumBoard from '../components/admin/CurriculumBoard.vue'
</script>

<template>
  <div class="page-container">
    <header class="page-header">
      <h1 class="page-title">Curriculum Planner</h1>
      <p class="page-subtitle">Design and modify academic curricula</p>
    </header>
    
    <div class="content-wrapper">
      <CurriculumBoard />
    </div>
  </div>
</template>

<style scoped>
.page-container {
  max-width: 1400px;
  margin: 0 auto;
}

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
</style>
