<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useQueryClient } from '@tanstack/vue-query'
import { 
  useApiV1ContentsList, 
  useApiV1ContentsDestroy,
  getApiV1ContentsListQueryKey 
} from '../api/contents/contents'
import { useApiV1CoursesRetrieve } from '../api/courses/courses'
import MaterialUploadModal from '../components/faculty/MaterialUploadModal.vue'
import Modal from '../components/common/Modal.vue'
import { useNotifications } from '../utils/notifications'
import type { Material, Course } from '../api/model'

const route = useRoute()
const queryClient = useQueryClient()
const { success: showSuccess, error: showError } = useNotifications()

const courseCode = computed(() => ((route.params.courseCode as string) || '').toLowerCase())

// Queries
const { data: courseResponse } = useApiV1CoursesRetrieve(courseCode)
const { data: materialsResponse, isLoading, isError, refetch } = useApiV1ContentsList(courseCode)
const { mutateAsync: deleteMaterial } = useApiV1ContentsDestroy()

const course = computed(() => (courseResponse?.value?.data as Course | undefined))
const materials = computed(() => (materialsResponse?.value?.data as Material[] | undefined) || [])

// Modal States
const isUploadModalOpen = ref(false)
const isDeleteModalOpen = ref(false)
const materialToDelete = ref<Material | null>(null)
const isDeleting = ref(false)

const formatBytes = (bytes?: number): string => {
  if (!bytes || bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const formatDate = (dateStr?: string): string => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString([], { dateStyle: 'medium' }) + ' at ' + date.toLocaleTimeString([], { timeStyle: 'short' })
}

const openUploadModal = () => {
  isUploadModalOpen.value = true
}

const handleUploadSuccess = () => {
  queryClient.invalidateQueries({ queryKey: getApiV1ContentsListQueryKey(courseCode) })
}

const confirmDelete = (material: Material) => {
  if ((material as any).indexing_status === 'indexing') {
    showError('Cannot delete material while AI indexing is actively processing the file.')
    return
  }
  materialToDelete.value = material
  isDeleteModalOpen.value = true
}

const handleDelete = async () => {
  if (!materialToDelete.value) return

  isDeleting.value = true
  try {
    await deleteMaterial({
      courseCode: courseCode.value,
      id: String(materialToDelete.value.id)
    })

    showSuccess(`"${materialToDelete.value.title}" removed successfully.`)
    isDeleteModalOpen.value = false
    materialToDelete.value = null
    queryClient.invalidateQueries({ queryKey: getApiV1ContentsListQueryKey(courseCode) })
  } catch (err: any) {
    const errorMsg = err.response?.data?.detail || 'Failed to delete material.'
    showError(errorMsg)
  } finally {
    isDeleting.value = false
  }
}
</script>

<template>
  <div class="manage-materials-page">
    <!-- Breadcrumb -->
    <nav class="breadcrumb-bar" aria-label="Breadcrumb">
      <router-link to="/faculty/dashboard" class="bc-link">Dashboard</router-link>
      <span class="bc-sep">/</span>
      <router-link to="/faculty/courses" class="bc-link">My Courses</router-link>
      <span class="bc-sep">/</span>
      <router-link :to="`/faculty/courses/${courseCode}`" class="bc-link">
        {{ course?.course_code?.toUpperCase() || courseCode.toUpperCase() }}
      </router-link>
      <span class="bc-sep">/</span>
      <span class="bc-current">Materials</span>
    </nav>

    <!-- Page Header -->
    <header class="page-header">
      <div class="header-info">
        <h1 class="page-title">Manage Course Materials</h1>
        <p class="page-subtitle">
          {{ course ? `${course.course_name} (${course.course_code.toUpperCase()})` : 'Course instructional content repository' }}
        </p>
      </div>

      <div class="header-actions">
        <button class="btn-upload" @click="openUploadModal">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>
          <span>Upload PDF Material</span>
        </button>
      </div>
    </header>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading-state">
      <div class="spinner"></div>
      <p>Loading course materials...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="isError" class="error-banner">
      <p>Failed to retrieve course materials.</p>
      <button class="btn-retry" @click="() => refetch()">Retry</button>
    </div>

    <!-- Empty State -->
    <div v-else-if="materials.length === 0" class="empty-state">
      <div class="empty-icon">
        <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
      </div>
      <h3>No Course Materials Uploaded</h3>
      <p>Upload lecture notes, syllabi, and reference PDF files for your enrolled students.</p>
      <button class="btn-upload" @click="openUploadModal">Upload First Material</button>
    </div>

    <!-- Materials Table -->
    <div v-else class="materials-table-container">
      <table class="materials-table">
        <thead>
          <tr>
            <th>Document Title</th>
            <th>File Size</th>
            <th>Uploaded By</th>
            <th>Uploaded Date</th>
            <th>AI Status</th>
            <th class="actions-header">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="mat in materials" :key="mat.id" class="material-row">
            <td class="cell-title">
              <div class="title-with-icon">
                <div class="pdf-badge">PDF</div>
                <div class="title-details">
                  <a 
                    v-if="mat.file" 
                    :href="mat.file" 
                    target="_blank" 
                    rel="noopener noreferrer" 
                    class="material-link"
                  >
                    {{ mat.title }}
                  </a>
                  <span v-else class="material-link-text">{{ mat.title }}</span>
                </div>
              </div>
            </td>
            <td class="cell-size">{{ formatBytes(mat.size_bytes) }}</td>
            <td class="cell-uploader">{{ mat.uploaded_by || 'Faculty' }}</td>
            <td class="cell-date">{{ formatDate(mat.uploaded_at) }}</td>
            <td class="cell-status">
              <span 
                class="status-pill"
                :class="`status-${(mat as any).indexing_status || 'completed'}`"
              >
                {{ (mat as any).indexing_status || 'completed' }}
              </span>
            </td>
            <td class="cell-actions">
              <div class="action-buttons">
                <a 
                  v-if="mat.file" 
                  :href="mat.file" 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  class="btn-icon-action" 
                  title="View / Download PDF"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
                </a>
                <button 
                  class="btn-icon-action btn-delete" 
                  title="Delete Material"
                  :disabled="(mat as any).indexing_status === 'indexing'"
                  @click="confirmDelete(mat)"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"></path><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"></path><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"></path></svg>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Upload Modal -->
    <MaterialUploadModal 
      :is-open="isUploadModalOpen"
      :course-code="courseCode"
      @close="isUploadModalOpen = false"
      @success="handleUploadSuccess"
    />

    <!-- Delete Confirmation Modal -->
    <Modal 
      :is-open="isDeleteModalOpen"
      title="Delete Material"
      @close="isDeleteModalOpen = false"
    >
      <div class="delete-dialog">
        <p>
          Are you sure you want to delete <strong>"{{ materialToDelete?.title }}"</strong>?
          This action will remove the document for all enrolled students.
        </p>
        <div class="modal-actions">
          <button 
            class="btn-cancel" 
            :disabled="isDeleting"
            @click="isDeleteModalOpen = false"
          >
            Cancel
          </button>
          <button 
            class="btn-confirm-delete" 
            :disabled="isDeleting"
            @click="handleDelete"
          >
            <span v-if="isDeleting" class="spinner-sm"></span>
            <span>{{ isDeleting ? 'Deleting...' : 'Delete Material' }}</span>
          </button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<style scoped>
.manage-materials-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.breadcrumb-bar {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  font-size: 14px;
  color: var(--color-text-secondary);
}

.bc-link {
  color: var(--color-primary);
  text-decoration: none;
  font-weight: 500;
}

.bc-link:hover {
  text-decoration: underline;
}

.bc-sep {
  color: var(--color-divider);
}

.bc-current {
  font-weight: 600;
  color: var(--color-text-primary);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: var(--spacing-md);
}

.page-title {
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  color: var(--color-text-primary);
  font-family: var(--font-family-display, 'Inter', sans-serif);
}

.page-subtitle {
  margin: var(--spacing-xs) 0 0 0;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.btn-upload {
  padding: 10px 18px;
  background-color: var(--color-primary);
  color: var(--color-neutral-surface);
  border: none;
  border-radius: var(--rounded-md);
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-upload:hover {
  background-color: var(--color-primary-dark);
}

.materials-table-container {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  overflow-x: auto;
}

.materials-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  font-size: 14px;
}

.materials-table th {
  background-color: var(--color-neutral-surface-variant);
  color: var(--color-text-secondary);
  font-weight: 600;
  padding: 14px 16px;
  border-bottom: 1px solid var(--color-divider);
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.materials-table td {
  padding: 14px 16px;
  border-bottom: 1px solid var(--color-divider);
  color: var(--color-text-primary);
  vertical-align: middle;
}

.material-row:last-child td {
  border-bottom: none;
}

.material-row:hover {
  background-color: var(--color-neutral-bg);
}

.cell-title {
  min-width: 260px;
}

.title-with-icon {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.pdf-badge {
  background-color: #FEE2E2;
  color: #B91C1C;
  font-weight: 700;
  font-size: 11px;
  padding: 3px 6px;
  border-radius: var(--rounded-sm);
}

.material-link {
  color: var(--color-primary);
  font-weight: 600;
  text-decoration: none;
}

.material-link:hover {
  text-decoration: underline;
}

.material-link-text {
  font-weight: 600;
}

.cell-size, .cell-uploader, .cell-date {
  color: var(--color-text-secondary);
  font-size: 13px;
  white-space: nowrap;
}

.status-pill {
  display: inline-block;
  padding: 3px 8px;
  border-radius: var(--rounded-full);
  font-size: 11px;
  font-weight: 600;
  text-transform: capitalize;
}

.status-completed {
  background-color: #D1FAE5;
  color: #065F46;
}

.status-pending {
  background-color: #FEF3C7;
  color: #92400E;
}

.status-indexing {
  background-color: #DBEAFE;
  color: #1E40AF;
  animation: pulse 1.5s infinite;
}

.status-failed {
  background-color: #FEE2E2;
  color: #991B1B;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.actions-header {
  text-align: right;
}

.cell-actions {
  text-align: right;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-xs);
}

.btn-icon-action {
  background: none;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  padding: 6px;
  color: var(--color-text-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
  text-decoration: none;
}

.btn-icon-action:hover {
  background-color: var(--color-neutral-surface-variant);
  color: var(--color-primary);
  border-color: var(--color-primary);
}

.btn-delete:hover {
  background-color: #FEE2E2;
  color: #B91C1C;
  border-color: #FCA5A5;
}

.btn-delete:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.loading-state, .error-banner, .empty-state {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  text-align: center;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-sm);
}

.empty-icon {
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-xs);
}

.empty-state h3 {
  margin: 0;
  color: var(--color-text-primary);
}

.empty-state p {
  margin: 0 0 var(--spacing-md) 0;
  color: var(--color-text-secondary);
  max-width: 440px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-sm);
  margin-top: var(--spacing-lg);
}

.btn-cancel {
  padding: 8px 16px;
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  cursor: pointer;
}

.btn-confirm-delete {
  padding: 8px 16px;
  background-color: var(--color-error);
  color: white;
  border: none;
  border-radius: var(--rounded-md);
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.btn-confirm-delete:hover {
  background-color: #DC2626;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid var(--color-divider);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin: 0 auto var(--spacing-sm) auto;
}

.spinner-sm {
  width: 14px;
  height: 14px;
  border: 2px solid white;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
