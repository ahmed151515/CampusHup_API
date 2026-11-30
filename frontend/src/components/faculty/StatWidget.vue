<script setup lang="ts">
defineProps<{
  title: string
  value: string | number
  subtitle?: string
  badge?: string
  variant?: 'primary' | 'accent' | 'success' | 'warning'
  clickable?: boolean
}>()

const emit = defineEmits<{
  (e: 'click'): void
}>()
</script>

<template>
  <div 
    class="stat-widget" 
    :class="[variant ? `variant-${variant}` : 'variant-primary', { 'is-clickable': clickable }]"
    @click="clickable && emit('click')"
  >
    <div class="stat-header">
      <span class="stat-title">{{ title }}</span>
      <span v-if="badge" class="stat-badge">{{ badge }}</span>
      <div v-if="$slots.icon" class="stat-icon-wrapper">
        <slot name="icon" />
      </div>
    </div>
    
    <div class="stat-body">
      <div class="stat-value">{{ value }}</div>
      <p v-if="subtitle" class="stat-subtitle">{{ subtitle }}</p>
    </div>
  </div>
</template>

<style scoped>
.stat-widget {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: all 0.2s ease-in-out;
  position: relative;
  overflow: hidden;
}

.stat-widget.is-clickable {
  cursor: pointer;
}

.stat-widget.is-clickable:hover {
  border-color: var(--color-primary);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 109, 119, 0.08);
}

.stat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-sm);
}

.stat-title {
  font-size: 13px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--color-text-secondary);
}

.stat-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: var(--rounded-full);
  background-color: var(--color-neutral-surface-variant);
  color: var(--color-text-secondary);
}

.stat-icon-wrapper {
  color: var(--color-primary);
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-body {
  margin-top: auto;
}

.stat-value {
  font-family: var(--font-family-display, 'Inter', sans-serif);
  font-size: 32px;
  font-weight: 700;
  color: var(--color-text-primary);
  line-height: 1.1;
}

.stat-subtitle {
  margin: var(--spacing-xs) 0 0 0;
  font-size: 13px;
  color: var(--color-text-secondary);
}

/* Variant Accents */
.variant-primary {
  border-top: 3px solid var(--color-primary);
}

.variant-accent {
  border-top: 3px solid var(--color-accent);
}

.variant-success {
  border-top: 3px solid var(--color-success);
}

.variant-warning {
  border-top: 3px solid #D97706;
}
</style>
