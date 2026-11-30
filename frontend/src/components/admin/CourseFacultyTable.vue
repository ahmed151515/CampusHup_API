<script setup lang="ts">
import type { CourseFaculty } from '../../api/model'
import DataTable from '../common/DataTable.vue'

const props = defineProps<{
  courseFaculty: CourseFaculty[]
  loading?: boolean
}>()

const emit = defineEmits<{
  (e: 'deactivate', id: number): void
}>()

const columns = [
  { key: 'faculty', label: 'Faculty ID' },
  { key: 'faculty_name', label: 'Name' },
  { key: 'academic_year', label: 'Academic Year' },
  { key: 'semester', label: 'Semester' },
  { key: 'is_active', label: 'Status' }
]

const formatSemester = (sem: string) => {
  if (sem === '1') return 'Semester 1'
  if (sem === '2') return 'Semester 2'
  if (sem === 'SUMMER') return 'Summer'
  return sem
}
</script>

<template>
  <div class="course-faculty-table">
    <DataTable
      :data="courseFaculty"
      :columns="columns"
      :loading="loading"
      emptyMessage="No faculty members assigned to this course."
    >
      <template #cell(semester)="{ value }">
        {{ formatSemester(value) }}
      </template>

      <template #cell(is_active)="{ value }">
        <span 
          class="status-badge" 
          :class="value ? 'status-active' : 'status-inactive'"
        >
          {{ value ? 'Active' : 'Inactive' }}
        </span>
      </template>

      <template #actions="{ row }">
        <div class="action-buttons">
          <button 
            v-if="row.is_active" 
            class="btn-action-text btn-danger" 
            @click="emit('deactivate', row.id)"
            title="Deactivate Faculty"
          >
            Deactivate
          </button>
          <span v-else class="text-disabled">Deactivated</span>
        </div>
      </template>
    </DataTable>
  </div>
</template>

<style scoped>
.course-faculty-table {
  width: 100%;
}

.status-badge {
  display: inline-block;
  padding: 4px 8px;
  border-radius: var(--rounded-full, 9999px);
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status-active {
  background-color: #d1fae5;
  color: #065f46;
}

.status-inactive {
  background-color: #f3f4f6;
  color: #374151;
}

.action-buttons {
  display: flex;
  align-items: center;
}

.btn-action-text {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: var(--rounded-md, 4px);
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--color-primary, #0056b3);
}

.btn-action-text:hover {
  background-color: var(--color-neutral-surface-variant, #f3f4f6);
}

.btn-danger {
  color: #dc2626;
}

.btn-danger:hover {
  background-color: #fee2e2;
}

.text-disabled {
  font-size: 0.875rem;
  color: var(--color-text-secondary, #9ca3af);
  font-style: italic;
}
</style>
