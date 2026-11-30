<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AssignmentSubmissionTable from '../components/admin/AssignmentSubmissionTable.vue'
import { useApiV1AssignmentsSubmissionsList } from '../api/submissions/submissions'
import { useApiV1AccountsStudentsList } from '../api/students/students'
import { useApiV1AssignmentsList } from '../api/assignments/assignments'

const route = useRoute()
const router = useRouter()

const courseCode = computed(() => (route.params.courseCode as string) || '')
const assignmentId = computed(() => Number(route.params.assignmentId) || 0)

const statusFilter = ref<'all' | 'pending' | 'graded' | 'late'>('all')

// API Queries
const { data: submissionsResponse, isLoading: isLoadingSubmissions, isError: isSubmissionsError, error: submissionsError } = 
  useApiV1AssignmentsSubmissionsList(courseCode, assignmentId)

const { data: studentsResponse } = useApiV1AccountsStudentsList()

const { data: assignmentsResponse } = useApiV1AssignmentsList(courseCode)

const currentAssignment = computed(() => {
  return (assignmentsResponse.value?.data || []).find(a => a.id === assignmentId.value)
})

const filteredSubmissions = computed(() => {
  const list = submissionsResponse.value?.data || []
  if (statusFilter.value === 'all') return list
  return list.filter(s => s.status === statusFilter.value)
})

const goBack = () => {
  router.push(`/admin/courses/${courseCode.value}/assignments`)
}
</script>

<template>
  <div class="page-container">
    <div class="navigation-row">
      <button class="btn-back" @click="goBack">
        ← Back to Assignments
      </button>
    </div>

    <!-- Persistent Read-Only View Banner -->
    <div class="read-only-banner">
      <span class="banner-icon">ℹ️</span>
      <span class="banner-text">Read-Only View: Administrator account is restricted from submitting or editing grades.</span>
    </div>

    <header class="page-header">
      <h1 class="page-title">Assignment Submissions</h1>
      <p class="page-subtitle" v-if="currentAssignment">
        Submissions for assignment <strong>{{ currentAssignment.title }}</strong> in <code>{{ courseCode }}</code>
      </p>
      <p class="page-subtitle" v-else>
        Submissions for assignment in <code>{{ courseCode }}</code>
      </p>
    </header>

    <div v-if="isSubmissionsError" class="error-banner">
      {{ (submissionsError as any)?.message || 'Error loading assignment submissions.' }}
    </div>

    <div class="content-card">
      <div class="filter-row">
        <label for="statusFilter" class="filter-label">Filter by status:</label>
        <select id="statusFilter" v-model="statusFilter" class="select-filter">
          <option value="all">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="graded">Graded</option>
          <option value="late">Late</option>
        </select>
      </div>

      <AssignmentSubmissionTable 
        :submissions="filteredSubmissions" 
        :loading="isLoadingSubmissions"
        :studentsList="studentsResponse?.data || []"
      />
    </div>
  </div>
</template>

<style scoped>
.page-container {
  max-width: 1200px;
  margin: 0 auto;
}

.navigation-row {
  margin-bottom: var(--spacing-md, 16px);
}

.btn-back {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-primary, #0056b3);
  font-weight: 500;
  padding: 4px 8px;
  border-radius: var(--rounded-md, 4px);
}

.btn-back:hover {
  background-color: var(--color-neutral-surface-variant, #f3f4f6);
}

.read-only-banner {
  background-color: #eff6ff;
  border: 1px solid #bfdbfe;
  color: #1e3a8a;
  padding: 12px 16px;
  border-radius: var(--rounded-md, 6px);
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 500;
}

.banner-icon {
  font-size: 1.2rem;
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

code {
  background-color: var(--color-neutral-surface-variant, #f3f4f6);
  padding: 2px 6px;
  border-radius: var(--rounded-sm, 4px);
  font-family: monospace;
}

.content-card {
  background: var(--color-neutral-bg, #fff);
  padding: 24px;
  border-radius: var(--rounded-lg, 8px);
  border: 1px solid var(--color-divider, #eee);
  box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}

.error-banner {
  background-color: #fee2e2;
  color: #b91c1c;
  padding: 12px 16px;
  border-radius: 6px;
  margin-bottom: 16px;
  font-weight: 500;
}

.filter-row {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.filter-label {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--color-text-secondary, #666);
}

.select-filter {
  padding: 6px 12px;
  border: 1px solid var(--color-divider, #ccc);
  border-radius: 4px;
  background-color: var(--color-neutral-bg, #fff);
  font-family: inherit;
  font-size: 0.875rem;
  color: var(--color-text-primary, #333);
}
</style>
