<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQueryClient } from '@tanstack/vue-query'
import { useNotifications } from '../utils/notifications'
import Modal from '../components/common/Modal.vue'
import DataTable from '../components/common/DataTable.vue'
import {
  useApiV1AssignmentsList,
  useApiV1AssignmentsCreate,
  useApiV1AssignmentsUpdate,
  useApiV1AssignmentsDestroy,
  getApiV1AssignmentsListQueryKey
} from '../api/assignments/assignments'
import type { Assignment } from '../api/model'

const route = useRoute()
const router = useRouter()
const queryClient = useQueryClient()
const { success: showSuccess, error: showError } = useNotifications()

const courseCode = computed(() => (route.params.courseCode as string) || '')

// API Queries & Mutations
const { data: assignmentsResponse, isLoading, isError, error } = useApiV1AssignmentsList(courseCode)
const { mutateAsync: createAssignment } = useApiV1AssignmentsCreate()
const { mutateAsync: updateAssignment } = useApiV1AssignmentsUpdate()
const { mutateAsync: deleteAssignment } = useApiV1AssignmentsDestroy()

// Modal & Form State
const isModalOpen = ref(false)
const isDeleting = ref(false)
const submitting = ref(false)
const isEditing = ref(false)
const currentAssignmentId = ref<number | null>(null)

const formData = ref({
  title: '',
  description: '',
  due_date: '',
  max_grade: '100.00'
})

const columns = [
  { key: 'title', label: 'Title' },
  { key: 'due_date', label: 'Due Date' },
  { key: 'max_grade', label: 'Max Grade' }
]

const formatDateTime = (dtStr: string) => {
  if (!dtStr) return ''
  const date = new Date(dtStr)
  return date.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}

const openCreateModal = () => {
  isEditing.value = false
  currentAssignmentId.value = null
  formData.value = {
    title: '',
    description: '',
    due_date: '',
    max_grade: '100.00'
  }
  isModalOpen.value = true
}

const openEditModal = (assignment: Assignment) => {
  isEditing.value = true
  currentAssignmentId.value = assignment.id
  
  // Format due_date for datetime-local input (YYYY-MM-DDTHH:MM)
  let formattedDate = ''
  if (assignment.due_date) {
    const d = new Date(assignment.due_date)
    const year = d.getFullYear()
    const month = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    const hours = String(d.getHours()).padStart(2, '0')
    const minutes = String(d.getMinutes()).padStart(2, '0')
    formattedDate = `${year}-${month}-${day}T${hours}:${minutes}`
  }

  formData.value = {
    title: assignment.title,
    description: assignment.description,
    due_date: formattedDate,
    max_grade: assignment.max_grade
  }
  isModalOpen.value = true
}

const saveAssignment = async () => {
  if (!formData.value.title || !formData.value.description || !formData.value.due_date || !formData.value.max_grade) {
    showError('All fields are required.')
    return
  }

  // Edge case: Warning if due date is in the past
  const dueDate = new Date(formData.value.due_date)
  if (dueDate < new Date()) {
    const proceed = confirm('Warning: The selected due date is in the past. Do you still want to proceed?')
    if (!proceed) return
  }

  submitting.value = true
  try {
    const payload = {
      title: formData.value.title,
      description: formData.value.description,
      due_date: dueDate.toISOString(),
      max_grade: formData.value.max_grade
    }

    if (isEditing.value && currentAssignmentId.value !== null) {
      const res = await updateAssignment({
        courseCode: courseCode.value,
        id: String(currentAssignmentId.value),
        data: payload as any
      })
      if (res.status === 200) {
        showSuccess('Assignment updated successfully.')
      } else {
        showError('Failed to update assignment.')
      }
    } else {
      const res = await createAssignment({
        courseCode: courseCode.value,
        data: payload as any
      })
      if (res.status === 201) {
        showSuccess('Assignment created successfully.')
      } else {
        showError('Failed to create assignment.')
      }
    }

    queryClient.invalidateQueries({ queryKey: getApiV1AssignmentsListQueryKey(courseCode.value) })
    isModalOpen.value = false
  } catch (err: any) {
    const errMsg = err?.response?.data?.detail || err?.message || 'An error occurred.'
    showError(`Error: ${errMsg}`)
  } finally {
    submitting.value = false
  }
}

const confirmDelete = (assignment: Assignment) => {
  currentAssignmentId.value = assignment.id
  isDeleting.value = true
}

const handleDelete = async () => {
  if (currentAssignmentId.value === null) return
  
  submitting.value = true
  try {
    await deleteAssignment({
      courseCode: courseCode.value,
      id: String(currentAssignmentId.value)
    })
    
    // Django REST Framework returns 204 No Content on delete
    showSuccess('Assignment deleted successfully.')
    queryClient.invalidateQueries({ queryKey: getApiV1AssignmentsListQueryKey(courseCode.value) })
    isDeleting.value = false
    currentAssignmentId.value = null
  } catch (err: any) {
    showError(`Error deleting assignment: ${err?.response?.data?.detail || err?.message}`)
  } finally {
    submitting.value = false
  }
}

const viewSubmissions = (assignmentId: number) => {
  router.push(`/admin/courses/${courseCode.value}/assignments/${assignmentId}/submissions`)
}
</script>

<template>
  <div class="page-container">
    <div class="navigation-row">
      <button class="btn-back" @click="router.push('/admin/courses')">
        ← Back to Courses
      </button>
    </div>

    <header class="page-header">
      <div class="header-main">
        <div>
          <h1 class="page-title">Manage Assignments</h1>
          <p class="page-subtitle">Create and update course assignments for <code>{{ courseCode }}</code></p>
        </div>
        <button class="btn-primary" @click="openCreateModal">
          Create Assignment
        </button>
      </div>
    </header>

    <div v-if="isError" class="error-banner">
      {{ (error as any)?.message || 'Error loading assignments.' }}
    </div>

    <div class="content-card">
      <DataTable
        :data="assignmentsResponse?.data || []"
        :columns="columns"
        :loading="isLoading"
        emptyMessage="No assignments found for this course."
      >
        <template #cell(due_date)="{ value }">
          {{ formatDateTime(value) }}
        </template>
        
        <template #cell(max_grade)="{ value }">
          {{ Number(value).toFixed(2) }}
        </template>

        <template #actions="{ row }">
          <div class="action-buttons">
            <button class="btn-action-text" @click="viewSubmissions(row.id)">
              Submissions
            </button>
            <button class="btn-icon" @click="openEditModal(row)" title="Edit">✏️</button>
            <button class="btn-icon btn-danger" @click="confirmDelete(row)" title="Delete">🗑️</button>
          </div>
        </template>
      </DataTable>
    </div>

    <!-- Create/Edit Modal -->
    <Modal
      :isOpen="isModalOpen"
      :title="isEditing ? 'Edit Assignment' : 'Create Assignment'"
      @close="isModalOpen = false"
    >
      <form @submit.prevent="saveAssignment" class="form-layout">
        <div class="form-group">
          <label for="assignTitle">Assignment Title <span class="required">*</span></label>
          <input
            id="assignTitle"
            v-model="formData.title"
            type="text"
            required
            placeholder="e.g. Midterm Essay"
            maxlength="200"
          />
        </div>

        <div class="form-group">
          <label for="assignDesc">Description <span class="required">*</span></label>
          <textarea
            id="assignDesc"
            v-model="formData.description"
            required
            rows="4"
            placeholder="Describe the task and submission guidelines..."
          ></textarea>
        </div>

        <div class="form-group">
          <label for="assignDueDate">Due Date & Time <span class="required">*</span></label>
          <input
            id="assignDueDate"
            v-model="formData.due_date"
            type="datetime-local"
            required
          />
        </div>

        <div class="form-group">
          <label for="assignMaxGrade">Max Grade <span class="required">*</span></label>
          <input
            id="assignMaxGrade"
            v-model="formData.max_grade"
            type="number"
            step="0.01"
            min="0"
            required
          />
        </div>
      </form>

      <template #footer>
        <button class="btn-secondary" @click="isModalOpen = false" :disabled="submitting">Cancel</button>
        <button class="btn-primary" @click="saveAssignment" :disabled="submitting">
          {{ submitting ? 'Saving...' : 'Save' }}
        </button>
      </template>
    </Modal>

    <!-- Delete Confirmation Modal -->
    <Modal
      :isOpen="isDeleting"
      title="Delete Assignment"
      @close="isDeleting = false"
    >
      <p class="delete-warning-text">
        Are you sure you want to permanently delete this assignment? All associated student submissions and grading history will be permanently deleted. This action cannot be undone.
      </p>

      <template #footer>
        <button class="btn-secondary" @click="isDeleting = false" :disabled="submitting">Cancel</button>
        <button class="btn-danger-confirm" @click="handleDelete" :disabled="submitting">
          {{ submitting ? 'Deleting...' : 'Delete Permanently' }}
        </button>
      </template>
    </Modal>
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

.page-header {
  margin-bottom: var(--spacing-xl, 32px);
}

.header-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.action-buttons {
  display: flex;
  gap: 8px;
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

.btn-icon {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  font-size: 1rem;
}

.btn-icon:hover {
  background-color: var(--color-neutral-surface-variant, #f3f4f6);
}

.btn-danger {
  color: #dc2626;
}

.btn-danger:hover {
  background-color: #fee2e2;
}

.form-layout {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group label {
  font-weight: 500;
  color: var(--color-text-primary, #333);
  font-size: 0.875rem;
}

.required {
  color: #b91c1c;
}

.form-group input,
.form-group textarea {
  padding: 8px 12px;
  border: 1px solid var(--color-divider, #ccc);
  border-radius: 4px;
  font-family: inherit;
  resize: vertical;
}

.btn-secondary {
  background-color: transparent;
  border: 1px solid var(--color-divider, #ccc);
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary {
  background-color: var(--color-primary, #0056b3);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.btn-primary:disabled, .btn-secondary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.delete-warning-text {
  color: #b91c1c;
  font-weight: 500;
  line-height: 1.5;
}

.btn-danger-confirm {
  background-color: #dc2626;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.btn-danger-confirm:hover {
  background-color: #b91c1c;
}

.btn-danger-confirm:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
