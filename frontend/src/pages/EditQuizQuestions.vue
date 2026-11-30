<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQueryClient } from '@tanstack/vue-query'
import { 
  useApiV1QuizRetrieve, 
  useApiV1QuizCreate, 
  useApiV1QuizUpdate,
  getApiV1QuizListQueryKey,
  getApiV1QuizRetrieveQueryKey
} from '../api/quizzes/quizzes'
import { useApiV1CoursesRetrieve } from '../api/courses/courses'
import QuestionEditorItem from '../components/faculty/QuestionEditorItem.vue'
import { useNotifications } from '../utils/notifications'
import type { QuizDetail, Course, QuestionWrite } from '../api/model'

const route = useRoute()
const router = useRouter()
const queryClient = useQueryClient()
const { success: showSuccess, error: showError } = useNotifications()

const courseCode = computed(() => ((route.params.courseCode as string) || '').toLowerCase())
const quizIdParam = computed(() => route.params.quizId as string | undefined)
const isEditMode = computed(() => !!quizIdParam.value)
const quizId = computed(() => (quizIdParam.value ? parseInt(quizIdParam.value, 10) : null))

// API Queries & Mutations
const { data: courseResponse } = useApiV1CoursesRetrieve(courseCode)
const { data: quizResponse, isLoading: isQuizLoading, isError: isQuizError } = useApiV1QuizRetrieve(
  courseCode,
  computed(() => String(quizId.value ?? '0')),
  { query: { enabled: computed(() => isEditMode.value && quizId.value !== null) } }
)

const { mutateAsync: createQuiz } = useApiV1QuizCreate()
const { mutateAsync: updateQuiz } = useApiV1QuizUpdate()

const course = computed(() => (courseResponse?.value?.data as Course | undefined))

// Form State
const title = ref('')
const description = ref('')
const durationMinutes = ref(30)
const questions = ref<QuestionWrite[]>([])
const isSaving = ref(false)
const isLocked = ref(false)
const validationErrors = ref<string[]>([])

// Populate form data if in edit mode
const populateFromQuiz = (quizData: QuizDetail & { questions?: QuestionWrite[] }) => {
  title.value = quizData.title
  description.value = quizData.description || ''
  durationMinutes.value = quizData.duration_minutes || 30
  
  if (quizData.questions && quizData.questions.length > 0) {
    questions.value = JSON.parse(JSON.stringify(quizData.questions))
  } else {
    questions.value = []
  }
}

watch(quizResponse, (resp) => {
  if (resp?.data) {
    populateFromQuiz(resp.data as QuizDetail & { questions?: QuestionWrite[] })
  }
}, { immediate: true })

onMounted(() => {
  if (!isEditMode.value && questions.value.length === 0) {
    // Add default initial MCQ question
    addQuestion('mcq')
  }
})

// Dynamic Calculations
const totalPoints = computed(() => {
  return questions.value.reduce((acc, q) => acc + (q.marks || 0), 0)
})

const addQuestion = (type: 'mcq' | 'essay') => {
  if (isLocked.value) return
  const nextOrder = questions.value.length
  const newQuestion: QuestionWrite = {
    id: 0,
    text: '',
    order: nextOrder,
    marks: type === 'mcq' ? 2 : 5,
    question_type: type,
    choice_1: type === 'mcq' ? '' : undefined,
    choice_2: type === 'mcq' ? '' : undefined,
    choice_3: type === 'mcq' ? '' : undefined,
    choice_4: type === 'mcq' ? '' : undefined,
    correct_choice: type === 'mcq' ? 1 : null
  }
  questions.value.push(newQuestion)
}

const handleRemoveQuestion = (index: number) => {
  if (isLocked.value) return
  questions.value.splice(index, 1)
  questions.value.forEach((q, idx) => {
    q.order = idx
  })
}

const handleMoveUp = (index: number) => {
  if (isLocked.value || index === 0) return
  const temp = questions.value[index]
  questions.value[index] = questions.value[index - 1]
  questions.value[index - 1] = temp
  questions.value.forEach((q, idx) => {
    q.order = idx
  })
}

const handleMoveDown = (index: number) => {
  if (isLocked.value || index >= questions.value.length - 1) return
  const temp = questions.value[index]
  questions.value[index] = questions.value[index + 1]
  questions.value[index + 1] = temp
  questions.value.forEach((q, idx) => {
    q.order = idx
  })
}

const validateQuiz = (): boolean => {
  const errors: string[] = []

  if (!title.value.trim()) {
    errors.push('Quiz title is required.')
  }

  if (!durationMinutes.value || durationMinutes.value < 1) {
    errors.push('Duration must be at least 1 minute.')
  }

  if (questions.value.length === 0) {
    errors.push('Quiz must contain at least one question.')
  }

  questions.value.forEach((q, idx) => {
    const qNum = idx + 1
    if (!q.text || !q.text.trim()) {
      errors.push(`Question Q${qNum} is missing a problem statement / prompt.`)
    }
    if (!q.marks || q.marks < 1) {
      errors.push(`Question Q${qNum} points must be at least 1.`)
    }

    if (q.question_type === 'mcq') {
      if (!q.choice_1?.trim() || !q.choice_2?.trim() || !q.choice_3?.trim() || !q.choice_4?.trim()) {
        errors.push(`Question Q${qNum} (MCQ) requires all 4 choice options to be filled.`)
      }
      if (!q.correct_choice || ![1, 2, 3, 4].includes(q.correct_choice)) {
        errors.push(`Question Q${qNum} (MCQ) must have a correct choice selected.`)
      }
    }
  })

  validationErrors.value = errors
  return errors.length === 0
}

const handleSaveQuiz = async () => {
  if (!validateQuiz()) {
    showError(validationErrors.value[0])
    return
  }

  isSaving.value = true
  try {
    // Format payload
    const payload = {
      title: title.value.trim(),
      description: description.value.trim(),
      duration_minutes: durationMinutes.value,
      questions: questions.value.map((q, idx) => ({
        id: q.id || undefined,
        text: q.text.trim(),
        order: idx,
        marks: q.marks || 1,
        question_type: q.question_type,
        choice_1: q.question_type === 'mcq' ? q.choice_1?.trim() : undefined,
        choice_2: q.question_type === 'mcq' ? q.choice_2?.trim() : undefined,
        choice_3: q.question_type === 'mcq' ? q.choice_3?.trim() : undefined,
        choice_4: q.question_type === 'mcq' ? q.choice_4?.trim() : undefined,
        correct_choice: q.question_type === 'mcq' ? (q.correct_choice || 1) : null
      }))
    }

    if (isEditMode.value && quizId.value) {
      await updateQuiz({
        courseCode: courseCode.value,
        id: String(quizId.value),
        data: payload as any
      })
      showSuccess(`Quiz "${title.value}" updated successfully.`)
      queryClient.invalidateQueries({ queryKey: getApiV1QuizRetrieveQueryKey(courseCode, String(quizId.value)) })
    } else {
      await createQuiz({
        courseCode: courseCode.value,
        data: payload as any
      })
      showSuccess(`Quiz "${title.value}" created successfully.`)
    }

    queryClient.invalidateQueries({ queryKey: getApiV1QuizListQueryKey(courseCode) })
    router.push(`/faculty/courses/${courseCode.value}/quizzes`)
  } catch (err: any) {
    const detail = err.response?.data?.detail || 'Failed to save quiz.'
    if (detail.includes('already has student submissions')) {
      isLocked.value = true
      validationErrors.value = [detail]
    }
    showError(detail)
  } finally {
    isSaving.value = false
  }
}
</script>

<template>
  <div class="edit-quiz-page">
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
      <router-link :to="`/faculty/courses/${courseCode}/quizzes`" class="bc-link">Quizzes</router-link>
      <span class="bc-sep">/</span>
      <span class="bc-current">{{ isEditMode ? 'Edit Quiz' : 'Create Quiz' }}</span>
    </nav>

    <!-- Header -->
    <header class="page-header">
      <div class="header-info">
        <h1 class="page-title">{{ isEditMode ? 'Edit Quiz & Questions' : 'Create New Assessment' }}</h1>
        <p class="page-subtitle">
          {{ course ? `${course.course_name} (${course.course_code.toUpperCase()})` : '' }} &bull; Configure assessment rules and questions
        </p>
      </div>

      <div class="header-actions">
        <button 
          type="button" 
          class="btn-cancel" 
          :disabled="isSaving"
          @click="router.push(`/faculty/courses/${courseCode}/quizzes`)"
        >
          Cancel
        </button>
        <button 
          type="button" 
          class="btn-save" 
          :disabled="isSaving || isLocked"
          @click="handleSaveQuiz"
        >
          <span v-if="isSaving" class="spinner-sm"></span>
          <span>{{ isSaving ? 'Saving...' : (isEditMode ? 'Save Changes' : 'Publish Quiz') }}</span>
        </button>
      </div>
    </header>

    <!-- Submission Lock Banner -->
    <div v-if="isLocked" class="locked-banner">
      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
      <div>
        <strong>Quiz is locked:</strong> Student submissions have been recorded for this assessment. Editing questions or altering parameters is restricted to maintain grading integrity.
      </div>
    </div>

    <!-- Validation Errors Alert -->
    <div v-if="validationErrors.length > 0" class="validation-alert">
      <div class="alert-title">Please correct the following before saving:</div>
      <ul>
        <li v-for="(err, idx) in validationErrors" :key="idx">{{ err }}</li>
      </ul>
    </div>

    <!-- Loading State for Edit -->
    <div v-if="isEditMode && isQuizLoading" class="loading-container">
      <div class="spinner"></div>
      <p>Loading quiz details and questions...</p>
    </div>

    <!-- Error State for Edit -->
    <div v-else-if="isEditMode && isQuizError" class="error-container">
      <p>Failed to load quiz details. Please return to quizzes list.</p>
      <button class="btn-cancel" @click="router.push(`/faculty/courses/${courseCode}/quizzes`)">Back to Quizzes</button>
    </div>

    <!-- Editor Body -->
    <div v-else class="editor-layout">
      <!-- Left Column: Quiz Parameters -->
      <div class="settings-card">
        <h2 class="card-section-title">Quiz Settings</h2>

        <div class="form-group">
          <label for="quiz-title" class="field-label">Quiz Title <span class="required">*</span></label>
          <input 
            id="quiz-title"
            v-model="title"
            type="text" 
            class="form-input" 
            placeholder="e.g. Midterm Assessment: Algorithms" 
            maxlength="255"
            :disabled="isLocked"
            required
          />
        </div>

        <div class="form-group">
          <label for="quiz-duration" class="field-label">Time Limit (Minutes) <span class="required">*</span></label>
          <input 
            id="quiz-duration"
            v-model.number="durationMinutes"
            type="number" 
            min="1" 
            max="300"
            class="form-input" 
            :disabled="isLocked"
            required
          />
          <span class="field-hint">Enforced server-side during student submission</span>
        </div>

        <div class="form-group">
          <label for="quiz-description" class="field-label">Instructions / Description</label>
          <textarea 
            id="quiz-description"
            v-model="description"
            rows="3"
            class="form-textarea" 
            placeholder="Guidelines, allowed materials, or instructions for students..."
            :disabled="isLocked"
          ></textarea>
        </div>

        <!-- Summary Stat Widget in Sidebar -->
        <div class="quiz-summary-box">
          <div class="summary-item">
            <span class="summary-label">Total Questions</span>
            <span class="summary-value">{{ questions.length }}</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">Total Points</span>
            <span class="summary-value points-val">{{ totalPoints }} pts</span>
          </div>
        </div>
      </div>

      <!-- Right Column: Question Builder -->
      <div class="questions-builder">
        <div class="builder-header">
          <div class="builder-titles">
            <h2 class="card-section-title">Questions ({{ questions.length }})</h2>
            <p class="builder-subtitle">Construct questions, assign points, and define multiple-choice answer keys.</p>
          </div>

          <div v-if="!isLocked" class="add-buttons-group">
            <button 
              type="button" 
              class="btn-add-type btn-add-mcq"
              @click="addQuestion('mcq')"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="16"></line><line x1="8" y1="12" x2="16" y2="12"></line></svg>
              <span>+ Add MCQ</span>
            </button>
            <button 
              type="button" 
              class="btn-add-type btn-add-essay"
              @click="addQuestion('essay')"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
              <span>+ Add Essay</span>
            </button>
          </div>
        </div>

        <!-- Empty State -->
        <div v-if="questions.length === 0" class="empty-questions">
          <p>No questions added to this quiz yet.</p>
          <div class="empty-actions">
            <button class="btn-add-type btn-add-mcq" @click="addQuestion('mcq')">+ Add Multiple Choice</button>
            <button class="btn-add-type btn-add-essay" @click="addQuestion('essay')">+ Add Essay</button>
          </div>
        </div>

        <!-- Question Cards List -->
        <div v-else class="questions-list">
          <QuestionEditorItem 
            v-for="(q, idx) in questions"
            :key="idx"
            :question="q"
            :index="idx"
            :total-count="questions.length"
            :read-only="isLocked"
            @remove="handleRemoveQuestion"
            @move-up="handleMoveUp"
            @move-down="handleMoveDown"
          />
        </div>

        <!-- Bottom Add Bar -->
        <div v-if="!isLocked && questions.length > 0" class="bottom-add-bar">
          <button 
            type="button" 
            class="btn-bottom-add"
            @click="addQuestion('mcq')"
          >
            + Add Another MCQ
          </button>
          <button 
            type="button" 
            class="btn-bottom-add"
            @click="addQuestion('essay')"
          >
            + Add Another Essay
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.edit-quiz-page {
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

.header-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.btn-cancel {
  padding: 10px 18px;
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-text-primary);
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
}

.btn-cancel:hover {
  background-color: var(--color-neutral-surface-variant);
}

.btn-save {
  padding: 10px 22px;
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

.btn-save:hover:not(:disabled) {
  background-color: var(--color-primary-dark);
}

.btn-save:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.locked-banner {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: 14px 18px;
  background-color: #FEF3C7;
  border: 1px solid #FCD34D;
  border-radius: var(--rounded-lg);
  color: #92400E;
  font-size: 14px;
}

.validation-alert {
  padding: 12px 18px;
  background-color: #FEF2F2;
  border: 1px solid #FCA5A5;
  border-radius: var(--rounded-lg);
  color: #B91C1C;
  font-size: 14px;
}

.alert-title {
  font-weight: 700;
  margin-bottom: 4px;
}

.validation-alert ul {
  margin: 0;
  padding-left: 20px;
}

.editor-layout {
  display: grid;
  grid-template-columns: 340px 1fr;
  gap: var(--spacing-lg);
  align-items: flex-start;
}

@media (max-width: 1024px) {
  .editor-layout {
    grid-template-columns: 1fr;
  }
}

.settings-card {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.card-section-title {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.field-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.required {
  color: var(--color-error);
}

.form-input, .form-textarea {
  padding: 10px 12px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-family: var(--font-family-body);
  font-size: 14px;
  color: var(--color-text-primary);
  transition: border-color 0.2s;
}

.form-input:focus, .form-textarea:focus {
  outline: none;
  border-color: var(--color-primary);
}

.field-hint {
  font-size: 12px;
  color: var(--color-text-secondary);
}

.quiz-summary-box {
  background-color: var(--color-neutral-surface-variant);
  border-radius: var(--rounded-md);
  padding: var(--spacing-md);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
  margin-top: var(--spacing-sm);
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-label {
  font-size: 13px;
  color: var(--color-text-secondary);
  font-weight: 500;
}

.summary-value {
  font-size: 15px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.points-val {
  color: var(--color-primary);
  font-size: 18px;
}

.questions-builder {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.builder-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: var(--spacing-sm);
}

.builder-subtitle {
  margin: var(--spacing-xs) 0 0 0;
  font-size: 13px;
  color: var(--color-text-secondary);
}

.add-buttons-group {
  display: flex;
  gap: var(--spacing-xs);
}

.btn-add-type {
  padding: 8px 14px;
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.2s;
}

.btn-add-mcq {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
  border-color: var(--color-primary);
}

.btn-add-mcq:hover {
  background-color: var(--color-primary);
  color: white;
}

.btn-add-essay {
  background-color: var(--color-neutral-surface);
  color: var(--color-text-primary);
}

.btn-add-essay:hover {
  background-color: var(--color-neutral-surface-variant);
  border-color: var(--color-primary);
}

.questions-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.empty-questions {
  background-color: var(--color-neutral-surface);
  border: 1px dashed var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-md);
  color: var(--color-text-secondary);
}

.empty-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.bottom-add-bar {
  display: flex;
  gap: var(--spacing-sm);
  justify-content: center;
  padding: var(--spacing-md);
  background-color: var(--color-neutral-surface);
  border: 1px dashed var(--color-divider);
  border-radius: var(--rounded-lg);
}

.btn-bottom-add {
  padding: 8px 16px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-size: 13px;
  font-weight: 600;
  color: var(--color-primary);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-bottom-add:hover {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
  border-color: var(--color-primary);
}

.loading-container, .error-container {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  text-align: center;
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
