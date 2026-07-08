<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <div class="stub-container">
    <div class="stub-icon">🚧</div>
    <h1 class="stub-title">Not Yet Available</h1>
    <p class="stub-subtitle">The page <code>{{ route.path }}</code> is under construction.</p>
  </div>
</template>

<style scoped>
.stub-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 400px;
  background-color: var(--color-neutral-surface);
  border-radius: var(--rounded-lg);
  border: 1px dashed var(--color-divider);
  padding: var(--spacing-xl);
  text-align: center;
}

.stub-icon {
  font-size: 48px;
  margin-bottom: var(--spacing-md);
}

.stub-title {
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-xs);
  font-size: 24px;
}

.stub-subtitle {
  color: var(--color-text-secondary);
}

code {
  background-color: var(--color-neutral-bg);
  padding: 2px 6px;
  border-radius: var(--rounded-sm);
  font-family: monospace;
}
</style>
