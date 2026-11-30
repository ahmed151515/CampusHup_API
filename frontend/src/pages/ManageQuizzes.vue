<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQueryClient } from '@tanstack/vue-query'
import { 
  useApiV1QuizList, 
  useApiV1QuizDestroy,
  getApiV1QuizListQueryKey 
} from '../api/quizzes/quizzes'
import { useApiV1CoursesRetrieve } from '../api/courses/courses'
import Modal from '../components/common/Modal.vue'
import { useNotifications } from '../utils/notifications'
import type { QuizList, Course } from '../api/model'

const route = useRoute()
const router = useRouter()
const queryClient = useQueryClient()
const { success: showSuccess, error: showError } = useNotifications()

const courseCode = computed(() => ((route.params.courseCode as string) || '').toLowerCase())

// Queries
const { data: courseResponse } = useApiV1CoursesRetrieve(courseCode)
const { data: quizzesResponse, isLoading, isError, refetch } = useApiV1QuizList(courseCode)
const { mutateAsync: deleteQuiz } = useApiV1QuizDestroy()

const course = computed(() => (courseResponse?.value?.data as Course | undefined))
const quizzes = computed(() => (quizzesResponse?.value?.data as QuizList[] | undefined) || [])

// Delete Modal State
const isDeleteModalOpen = ref(false)
const quizToDelete = ref<QuizList | null>(null)
const isDeleting = ref(false)

const confirmDelete = (quiz: QuizList) => {
  quizToDelete.value = quiz
  isDeleteModalOpen.value = true
}

const handleDelete = async () => {
  if (!quizToDelete.value) return

  isDeleting.value = true
  try {
    await deleteQuiz({
      courseCode: courseCode.value,
      id: String(quizToDelete.value.id)
    })

    showSuccess(`Quiz "${quizToDelete.value.title}" deleted successfully.`)
    isDeleteModalOpen.value = false
    quizToDelete.value = null
    queryClient.invalidateQueries({ queryKey: getApiV1QuizListQueryKey(courseCode) })
  } catch (err: any) {
    const detail = err.response?.data?.detail || 'Failed to delete quiz.'
    showError(detail)
  } finally {
    isDeleting.value = false
  }
}

const navigateToCreate = () => {
  router.push(`/faculty/courses/${courseCode.value}/quizzes/create`)
}

const navigateToEdit = (quizId: number) => {
  router.push(`/faculty/courses/${courseCode.value}/quizzes/${quizId}/edit`)
}
</script>

<template>
  <div class="manage-quizzes-page">
    <!-- Breadcrumbs -->
    <nav class="breadcrumb-bar" aria-label="Breadcrumb">
      <router-link to="/faculty/dashboard" class="bc-link">Dashboard</router-link>
      <span class="bc-sep">/</span>
      <router-link to="/faculty/courses" class="bc-link">My Courses</router-link>
      <span class="bc-sep">/</span>
      <router-link :to="`/faculty/courses/${courseCode}`" class="bc-link">
        {{ course?.course_code?.toUpperCase() || courseCode.toUpperCase() }}
      </router-link>
      <span class="bc-sep">/</span>
      <span class="bc-current">Quizzes</span>
    </nav>

    <!-- Page Header -->
    <header class="page-header">
      <div class="header-info">
        <h1 class="page-title">Course Quizzes & Assessments</h1>
        <p class="page-subtitle">
          {{ course ? `${course.course_name} (${course.course_code.toUpperCase()})` : 'Manage online quizzes and question banks' }}
        </p>
      </div>

      <div class="header-actions">
        <button class="btn-create" @click="navigateToCreate">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="16"></line><line x1="8" y1="12" x2="16" y2="12"></line></svg>
          <span>Create New Quiz</span>
        </button>
      </div>
    </header>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading-state">
      <div class="spinner"></div>
      <p>Loading course quizzes...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="isError" class="error-banner">
      <p>Failed to retrieve course quizzes.</p>
      <button class="btn-retry" @click="() => refetch()">Retry</button>
    </div>

    <!-- Empty State -->
    <div v-else-if="quizzes.length === 0" class="empty-state">
      <div class="empty-icon">
        <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
      </div>
      <h3>No Quizzes Created Yet</h3>
      <p>Create an interactive assessment with multiple choice and essay questions for your students.</p>
      <button class="btn-create" @click="navigateToCreate">Create First Quiz</button>
    </div>

    <!-- Quizzes Grid/List -->
    <div v-else class="quizzes-grid">
      <div v-for="quiz in quizzes" :key="quiz.id" class="quiz-card">
        <div class="quiz-card-header">
          <span class="duration-badge">
            <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
            {{ quiz.duration_minutes }} min limit
          </span>
          <span class="questions-count">{{ quiz.question_count || 0 }} Questions</span>
        </div>

        <div class="quiz-card-body">
          <h3 class="quiz-title">{{ quiz.title }}</h3>
          <p class="quiz-desc">{{ quiz.description || 'No special instructions provided.' }}</p>
        </div>

        <div class="quiz-card-actions">
          <button class="btn-edit-quiz" @click="navigateToEdit(quiz.id)">
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"></path><path d="m15 5 4 4"></path></svg>
            <span>Edit Quiz & Questions</span>
          </button>
          
          <button 
            class="btn-delete-quiz" 
            title="Delete Quiz"
            @click="confirmDelete(quiz)"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"></path><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"></path><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"></path></svg>
          </button>
        </div>
      </div>
    </div>

    <!-- Delete Modal -->
    <Modal 
      :is-open="isDeleteModalOpen"
      title="Delete Quiz"
      @close="isDeleteModalOpen = false"
    >
      <div class="delete-dialog">
        <p>
          Are you sure you want to delete quiz <strong>"{{ quizToDelete?.title }}"</strong>?
          All associated questions will also be removed.
        </p>
        <p class="delete-note">
          <strong>Note:</strong> Quizzes with existing student submissions cannot be deleted.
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
            <span>{{ isDeleting ? 'Deleting...' : 'Delete Quiz' }}</span>
          </button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<style scoped>
.manage-quizzes-page {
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

.btn-create {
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

.btn-create:hover {
  background-color: var(--color-primary-dark);
}

.quizzes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--spacing-lg);
}

.quiz-card {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: all 0.2s ease-in-out;
}

.quiz-card:hover {
  border-color: var(--color-primary-light);
  box-shadow: 0 4px 14px rgba(0, 109, 119, 0.06);
}

.quiz-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-sm);
}

.duration-badge {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-primary-dark);
  background-color: var(--color-primary-light);
  padding: 2px 8px;
  border-radius: var(--rounded-sm);
  display: flex;
  align-items: center;
  gap: 4px;
}

.questions-count {
  font-size: 12px;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.quiz-card-body {
  margin-bottom: var(--spacing-lg);
  flex-grow: 1;
}

.quiz-title {
  margin: 0 0 var(--spacing-xs) 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.quiz-desc {
  margin: 0;
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.quiz-card-actions {
  display: flex;
  gap: var(--spacing-xs);
  border-top: 1px solid var(--color-neutral-surface-variant);
  padding-top: var(--spacing-md);
}

.btn-edit-quiz {
  flex: 1;
  padding: 8px 14px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-text-primary);
  font-size: 13px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-edit-quiz:hover {
  background-color: var(--color-neutral-surface-variant);
  border-color: var(--color-primary);
  color: var(--color-primary);
}

.btn-delete-quiz {
  padding: 8px 10px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.btn-delete-quiz:hover {
  background-color: #FEE2E2;
  color: #B91C1C;
  border-color: #FCA5A5;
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
}

.delete-dialog {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.delete-note {
  font-size: 13px;
  color: var(--color-text-secondary);
  background-color: var(--color-neutral-surface-variant);
  padding: 8px 12px;
  border-radius: var(--rounded-md);
  margin: 0;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-sm);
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
