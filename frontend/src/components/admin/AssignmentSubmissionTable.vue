<script setup lang="ts">
import type { Submission } from '../../api/model'
import DataTable from '../common/DataTable.vue'

const props = defineProps<{
  submissions: Submission[]
  loading?: boolean
  studentsList?: any[] // Optional: list of students to check enrollment status
}>()

const columns = [
  { key: 'student', label: 'Student ID' },
  { key: 'student_name', label: 'Student Name' },
  { key: 'submitted_at', label: 'Submitted At' },
  { key: 'file', label: 'File' },
  { key: 'status', label: 'Status' },
  { key: 'grade', label: 'Grade' },
  { key: 'enrollment', label: 'Enrollment' }
]

const formatDateTime = (dtStr: string) => {
  if (!dtStr) return 'N/A'
  const date = new Date(dtStr)
  return date.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}

const getFileName = (url: string) => {
  if (!url) return ''
  return url.substring(url.lastIndexOf('/') + 1)
}

const getEnrollmentStatus = (studentId: string) => {
  if (!props.studentsList) return 'Active'
  const student = props.studentsList.find(s => s.college_id === studentId)
  if (!student) return 'Dropped'
  return student.is_active ? 'Active' : 'Dropped'
}
</script>

<template>
  <div class="assignment-submission-table">
    <DataTable
      :data="submissions"
      :columns="columns"
      :loading="loading"
      :pageSize="25"
      emptyMessage="No submissions found for this assignment."
    >
      <template #cell(submitted_at)="{ value }">
        {{ formatDateTime(value) }}
      </template>

      <template #cell(file)="{ value }">
        <a 
          v-if="value" 
          :href="value" 
          target="_blank" 
          class="file-link"
          title="Download submission file"
        >
          📄 {{ getFileName(value) || 'Download File' }}
        </a>
        <span v-else class="text-muted">-</span>
      </template>

      <template #cell(status)="{ value }">
        <span 
          class="status-badge" 
          :class="`status-${value}`"
        >
          {{ value }}
        </span>
      </template>

      <template #cell(grade)="{ value, row }">
        <span v-if="row.status === 'pending'" class="text-warning font-semibold">
          Pending
        </span>
        <span v-else class="font-semibold text-success">
          {{ value !== null ? `${Number(value).toFixed(2)}` : '-' }}
        </span>
      </template>

      <template #cell(enrollment)="{ row }">
        <span 
          class="enroll-badge" 
          :class="getEnrollmentStatus(row.student) === 'Active' ? 'enroll-active' : 'enroll-dropped'"
        >
          {{ getEnrollmentStatus(row.student) }}
        </span>
      </template>
    </DataTable>
  </div>
</template>

<style scoped>
.assignment-submission-table {
  width: 100%;
}

.file-link {
  color: var(--color-primary, #0056b3);
  text-decoration: none;
  font-weight: 500;
}

.file-link:hover {
  text-decoration: underline;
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

.status-pending {
  background-color: #fef3c7;
  color: #d97706;
}

.status-graded {
  background-color: #d1fae5;
  color: #065f46;
}

.status-late {
  background-color: #fee2e2;
  color: #dc2626;
}

.enroll-badge {
  display: inline-block;
  padding: 2px 6px;
  border-radius: var(--rounded-md, 4px);
  font-size: 0.75rem;
  font-weight: 500;
}

.enroll-active {
  background-color: #eff6ff;
  color: #1d4ed8;
}

.enroll-dropped {
  background-color: #f3f4f6;
  color: #4b5563;
  border: 1px dashed #d1d5db;
}

.text-muted {
  color: var(--color-text-secondary, #9ca3af);
}

.text-warning {
  color: #d97706;
}

.text-success {
  color: #059669;
}

.font-semibold {
  font-weight: 600;
}
</style>
