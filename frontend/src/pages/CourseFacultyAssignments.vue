<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQueryClient } from '@tanstack/vue-query'
import { useNotifications } from '../utils/notifications'
import Modal from '../components/common/Modal.vue'
import CourseFacultyTable from '../components/admin/CourseFacultyTable.vue'
import {
  useApiV1CoursesFacultyList,
  useApiV1CoursesFacultyCreate,
  useApiV1CoursesFacultyDeactivatePartialUpdate,
  getApiV1CoursesFacultyListQueryKey
} from '../api/course-faculty/course-faculty'
import { useApiV1AccountsFacultyList } from '../api/faculty/faculty'
import type { CourseFaculty } from '../api/model'

const route = useRoute()
const router = useRouter()
const queryClient = useQueryClient()
const { success: showSuccess, error: showError } = useNotifications()

const courseCode = computed(() => (route.params.courseCode as string) || '')

// API Queries & Mutations
const { data: assignmentsResponse, isLoading, isError, error } = useApiV1CoursesFacultyList(courseCode)
const { data: facultyResponse, isLoading: isLoadingFaculty } = useApiV1AccountsFacultyList()
const { mutateAsync: assignFaculty } = useApiV1CoursesFacultyCreate()
const { mutateAsync: deactivateFaculty } = useApiV1CoursesFacultyDeactivatePartialUpdate()

// Modal State & Form Data
const isModalOpen = ref(false)
const submitting = ref(false)
const formData = ref({
  faculty: '',
  academic_year: '2026/2027',
  semester: '1' as '1' | '2' | 'SUMMER'
})

// Filter to only active faculty members
const activeFaculty = computed(() => {
  return facultyResponse.value?.data || []
})

const openAssignModal = () => {
  formData.value = {
    faculty: '',
    academic_year: '2026/2027',
    semester: '1'
  }
  isModalOpen.value = true
}

const handleAssign = async () => {
  if (!formData.value.faculty || !formData.value.academic_year || !formData.value.semester) {
    showError('All fields are required.')
    return
  }

  submitting.value = true
  try {
    const payload: CourseFaculty = {
      faculty: formData.value.faculty,
      academic_year: formData.value.academic_year,
      semester: formData.value.semester,
      // read-only values omitted or passed as empty
      id: 0,
      faculty_name: '',
      course: courseCode.value
    }
    
    const res = await assignFaculty({
      courseCourseCode: courseCode.value,
      data: payload
    })

    if (res.status === 201) {
      showSuccess('Faculty member successfully assigned to course.')
      queryClient.invalidateQueries({ queryKey: getApiV1CoursesFacultyListQueryKey(courseCode.value) })
      isModalOpen.value = false
    } else {
      showError('Failed to assign faculty member.')
    }
  } catch (err: any) {
    const errMsg = err?.response?.data?.detail || err?.response?.data?.faculty?.[0] || err?.message || 'An error occurred.'
    showError(`Error: ${errMsg}`)
  } finally {
    submitting.value = false
  }
}

const handleDeactivate = async (id: number) => {
  if (confirm('Are you sure you want to deactivate this faculty assignment?')) {
    try {
      const res = await deactivateFaculty({
        courseCourseCode: courseCode.value,
        id,
        // Send active=false payload or empty payload depending on backend PATCH expectations
        data: { is_active: false }
      })

      if (res.status === 200) {
        showSuccess('Faculty assignment successfully deactivated.')
        queryClient.invalidateQueries({ queryKey: getApiV1CoursesFacultyListQueryKey(courseCode.value) })
      } else {
        showError('Failed to deactivate faculty assignment.')
      }
    } catch (err: any) {
      showError(`Error: ${err?.response?.data?.detail || err?.message || 'Deactivation failed.'}`)
    }
  }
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
          <h1 class="page-title">Course Faculty Mapping</h1>
          <p class="page-subtitle">Assign and manage instructors for course <code>{{ courseCode }}</code></p>
        </div>
        <button class="btn-primary" @click="openAssignModal">
          Assign Faculty Member
        </button>
      </div>
    </header>

    <div v-if="isError" class="error-banner">
      {{ (error as any)?.message || 'Error loading course faculty mappings.' }}
    </div>

    <div class="content-card">
      <CourseFacultyTable 
        :courseFaculty="assignmentsResponse?.data || []" 
        :loading="isLoading" 
        @deactivate="handleDeactivate"
      />
    </div>

    <!-- Assign Faculty Modal -->
    <Modal 
      :isOpen="isModalOpen" 
      title="Assign Faculty Member" 
      @close="isModalOpen = false"
    >
      <form @submit.prevent="handleAssign" class="form-layout">
        <div class="form-group">
          <label for="facultySelect">Faculty Member <span class="required">*</span></label>
          <select id="facultySelect" v-model="formData.faculty" required :disabled="isLoadingFaculty">
            <option disabled value="">Select Faculty Member</option>
            <option v-for="fac in activeFaculty" :key="fac.college_id" :value="fac.college_id">
              {{ fac.first_name }} {{ fac.last_name }} ({{ fac.college_id }})
            </option>
          </select>
        </div>

        <div class="form-group">
          <label for="acadYear">Academic Year <span class="required">*</span></label>
          <input 
            id="acadYear" 
            v-model="formData.academic_year" 
            type="text" 
            required 
            placeholder="e.g. 2026/2027" 
            maxlength="9"
          />
        </div>

        <div class="form-group">
          <label for="semesterSelect">Semester <span class="required">*</span></label>
          <select id="semesterSelect" v-model="formData.semester" required>
            <option value="1">Semester 1</option>
            <option value="2">Semester 2</option>
            <option value="SUMMER">Summer</option>
          </select>
        </div>
      </form>

      <template #footer>
        <button class="btn-secondary" @click="isModalOpen = false" :disabled="submitting">Cancel</button>
        <button class="btn-primary" @click="handleAssign" :disabled="submitting">
          {{ submitting ? 'Assigning...' : 'Assign' }}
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
.form-group select {
  padding: 8px 12px;
  border: 1px solid var(--color-divider, #ccc);
  border-radius: 4px;
  font-family: inherit;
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
</style>
