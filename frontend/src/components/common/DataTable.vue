<script setup lang="ts">
import { computed, ref, watch } from 'vue'

const props = withDefaults(defineProps<{
  data: any[]
  columns: { key: string; label: string }[]
  pageSize?: number
  loading?: boolean
  emptyMessage?: string
}>(), {
  pageSize: 10,
  loading: false,
  emptyMessage: 'No records found'
})

const currentPage = ref(1)

// Reset pagination when data changes
watch(() => props.data, () => {
  currentPage.value = 1
}, { deep: true })

const totalPages = computed(() => {
  return Math.max(1, Math.ceil(props.data.length / props.pageSize))
})

const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * props.pageSize
  const end = start + props.pageSize
  return props.data.slice(start, end)
})

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}
</script>

<template>
  <div class="data-table-container">
    <table class="data-table">
      <thead>
        <tr>
          <th v-for="col in columns" :key="col.key">{{ col.label }}</th>
          <th v-if="$slots.actions" class="actions-col">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td :colspan="columns.length + ($slots.actions ? 1 : 0)" class="empty-state">
            Loading...
          </td>
        </tr>
        <tr v-else-if="paginatedData.length === 0">
          <td :colspan="columns.length + ($slots.actions ? 1 : 0)" class="empty-state">
            {{ emptyMessage }}
          </td>
        </tr>
        <tr v-for="(row, index) in paginatedData" :key="index" v-else>
          <td v-for="col in columns" :key="col.key">
            <slot :name="`cell(${col.key})`" :value="row[col.key]" :row="row">
              {{ row[col.key] }}
            </slot>
          </td>
          <td v-if="$slots.actions" class="actions-col">
            <slot name="actions" :row="row"></slot>
          </td>
        </tr>
      </tbody>
    </table>
    
    <div class="pagination" v-if="data.length > pageSize">
      <span class="pagination-info">Showing {{ (currentPage - 1) * pageSize + 1 }} to {{ Math.min(currentPage * pageSize, data.length) }} of {{ data.length }}</span>
      <div class="pagination-controls">
        <button class="btn-page" @click="prevPage" :disabled="currentPage === 1">Prev</button>
        <span class="page-current">{{ currentPage }} / {{ totalPages }}</span>
        <button class="btn-page" @click="nextPage" :disabled="currentPage === totalPages">Next</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.data-table-container {
  background: var(--color-neutral-bg, #fff);
  border-radius: var(--rounded-md, 6px);
  border: 1px solid var(--color-divider, #eee);
  overflow: hidden;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th, .data-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid var(--color-divider, #eee);
}

.data-table th {
  background-color: var(--color-neutral-surface-variant, #f9f9f9);
  font-weight: 600;
  color: var(--color-text-secondary, #666);
}

.empty-state {
  text-align: center;
  padding: 48px;
  color: var(--color-text-secondary, #666);
  font-style: italic;
}

.actions-col {
  width: 1%;
  white-space: nowrap;
}

.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background-color: var(--color-neutral-surface-variant, #f9f9f9);
}

.pagination-info {
  font-size: 0.875rem;
  color: var(--color-text-secondary, #666);
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-page {
  padding: 6px 12px;
  border: 1px solid var(--color-divider, #ddd);
  background: var(--color-neutral-bg, #fff);
  border-radius: 4px;
  cursor: pointer;
}

.btn-page:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-current {
  font-size: 0.875rem;
}
</style>
