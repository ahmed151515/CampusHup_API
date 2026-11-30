<script setup lang="ts">
import { useApiV1CoursesList } from '../../api/courses/courses'
import DataTable from '../common/DataTable.vue'

const emit = defineEmits<{
  (e: 'edit', course_code: string): void
  (e: 'delete', course_code: string): void
}>()

const columns = [
  { key: 'course_code', label: 'Code' },
  { key: 'course_name', label: 'Name' },
  { key: 'credit_hours', label: 'Credits' },
  { key: 'prerequisites', label: 'Prerequisites' }
]

const { data: response, isLoading, isError, error } = useApiV1CoursesList()
</script>

<template>
  <div class="course-list">
    <div class="list-header">
      <h2>Courses</h2>
      <button class="btn-primary" @click="$emit('edit', '')">Add Course</button>
    </div>
    
    <div v-if="isError" class="error-banner">
      {{ (error as any)?.message || 'Error loading courses.' }}
    </div>

    <DataTable 
      :data="response?.data || []" 
      :columns="columns" 
      :loading="isLoading"
      emptyMessage="No courses found."
    >
      <template #cell(prerequisites)="{ row }">
        <div class="prereq-tags" v-if="row.prerequisites && row.prerequisites.length > 0">
          <span class="tag" v-for="p in row.prerequisites" :key="p">{{ p.toUpperCase() }}</span>
        </div>
        <span v-else class="text-muted">None</span>
      </template>

      <template #actions="{ row }">
        <div class="action-buttons">
          <router-link :to="`/admin/courses/${row.course_code}/faculty`" class="btn-link-action" title="Faculty Mappings">
            👥 Faculty
          </router-link>
          <router-link :to="`/admin/courses/${row.course_code}/assignments`" class="btn-link-action" title="Manage Assignments">
            📝 Assignments
          </router-link>
          <button class="btn-icon" @click="$emit('edit', row.course_code)" title="Edit">✏️</button>
          <button class="btn-icon btn-danger" @click="$emit('delete', row.course_code)" title="Remove">🗑️</button>
        </div>
      </template>
    </DataTable>
  </div>
</template>

<style scoped>
.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.list-header h2 {
  margin: 0;
  color: var(--color-text-primary, #333);
}

.btn-primary {
  background-color: var(--color-primary, #0056b3);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: var(--rounded-md, 6px);
  cursor: pointer;
  font-weight: 500;
  transition: background-color 0.2s;
}

.btn-primary:hover {
  background-color: var(--color-primary-dark, #004494);
}

.action-buttons {
  display: flex;
  gap: 8px;
  align-items: center;
}

.btn-link-action {
  color: var(--color-primary, #0056b3);
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 500;
  padding: 4px 8px;
  border-radius: var(--rounded-md, 4px);
  transition: background-color 0.2s;
  white-space: nowrap;
}

.btn-link-action:hover {
  background-color: var(--color-neutral-surface-variant, #f3f4f6);
}

.btn-icon {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  font-size: 1rem;
}

.btn-icon:hover {
  background-color: var(--color-neutral-surface-variant, #f9f9f9);
}

.error-banner {
  background-color: #fee2e2;
  color: #b91c1c;
  padding: 12px 16px;
  border-radius: 6px;
  margin-bottom: 16px;
  font-weight: 500;
}

.prereq-tags {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.tag {
  background-color: var(--color-neutral-surface-variant, #e2e8f0);
  color: var(--color-text-secondary, #475569);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.text-muted {
  color: var(--color-text-disabled, #9ca3af);
  font-style: italic;
}
</style>
