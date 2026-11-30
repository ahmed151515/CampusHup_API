<script setup lang="ts">
import { useApiV1AccountsStudentsList } from '../../api/students/students'
import DataTable from '../common/DataTable.vue'

const emit = defineEmits<{
  (e: 'edit', college_id: string): void
  (e: 'delete', college_id: string): void
}>()

const columns = [
  { key: 'college_id', label: 'ID' },
  { key: 'first_name', label: 'First Name' },
  { key: 'last_name', label: 'Last Name' },
  { key: 'email', label: 'Email' },
  { key: 'department', label: 'Department' },
  { key: 'join_year', label: 'Join Year' },
  { key: 'gpa', label: 'GPA' }
]

const { data: response, isLoading, isError, error } = useApiV1AccountsStudentsList()
</script>

<template>
  <div class="student-list">
    <div class="list-header">
      <h2>Students</h2>
      <button class="btn-primary" @click="$emit('edit', '')">Register Student</button>
    </div>
    
    <div v-if="isError" class="error-banner">
      {{ (error as any)?.message || 'Error loading students.' }}
    </div>

    <DataTable 
      :data="response?.data || []" 
      :columns="columns" 
      :loading="isLoading"
      emptyMessage="No students found."
    >
      <template #cell(join_year)="{ row }">
        {{ row.student_profile?.join_date_year || 'N/A' }}
      </template>
      <template #cell(gpa)="{ row }">
        {{ row.student_profile?.gpa || '0.00' }}
      </template>
      <template #actions="{ row }">
        <div class="action-buttons">
          <button class="btn-icon" @click="$emit('edit', row.college_id)" title="Edit">✏️</button>
          <button class="btn-icon btn-danger" @click="$emit('delete', row.college_id)" title="Remove">🗑️</button>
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
</style>
