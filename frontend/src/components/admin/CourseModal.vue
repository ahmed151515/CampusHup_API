<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import Modal from '../common/Modal.vue'
import {
  useApiV1CoursesList,
  useApiV1CoursesCreate,
  useApiV1CoursesPartialUpdate,
  getApiV1CoursesListQueryKey
} from '../../api/courses/courses'
import type { Course } from '../../api/model/course'

const props = defineProps<{
  isOpen: boolean
  courseCode?: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'saved'): void
}>()

const queryClient = useQueryClient()
const isEditing = computed(() => !!props.courseCode)

const formData = ref<Partial<Course>>({
  course_code: '',
  course_name: '',
  description: '',
  credit_hours: 3,
  prerequisites: []
})
const selectedPrereqs = ref<string[]>([])

const errorMsg = ref('')
const loading = ref(false)

const { data: coursesResponse } = useApiV1CoursesList()
const { mutateAsync: createCourse } = useApiV1CoursesCreate()
const { mutateAsync: updateCourse } = useApiV1CoursesPartialUpdate()

watch(() => props.isOpen, (newVal) => {
  if (newVal) {
    errorMsg.value = ''
    if (isEditing.value && coursesResponse.value) {
      const existing = coursesResponse.value?.data?.find((c: Course) => c.course_code === props.courseCode)
      if (existing) {
        formData.value = {
          course_code: existing.course_code,
          course_name: existing.course_name,
          description: existing.description || '',
          credit_hours: existing.credit_hours,
          prerequisites: existing.prerequisites ? [...existing.prerequisites] : []
        }
        selectedPrereqs.value = existing.prerequisites ? [...existing.prerequisites] : []
      }
    } else {
      formData.value = { course_code: '', course_name: '', description: '', credit_hours: 3, prerequisites: [] }
      selectedPrereqs.value = []
    }
  }
})

const save = async () => {
  if (!formData.value.course_code || !formData.value.course_name || formData.value.credit_hours === undefined) {
    errorMsg.value = 'Code, Name, and Credit Hours are required.'
    return
  }

  loading.value = true
  errorMsg.value = ''
  
  try {
    const payload = {
      ...formData.value,
      prerequisites: selectedPrereqs.value
    }

    if (isEditing.value) {
      await updateCourse({ courseCode: props.courseCode!, data: payload as any })
    } else {
      await createCourse({ data: payload as any })
    }

    queryClient.invalidateQueries({ queryKey: getApiV1CoursesListQueryKey() })

    emit('saved')
    emit('close')
  } catch (err: any) {
    errorMsg.value = err?.response?.data?.detail || err?.message || 'An error occurred while saving.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <Modal 
    :isOpen="isOpen" 
    :title="isEditing ? 'Edit Course' : 'Add Course'" 
    @close="$emit('close')"
  >
    <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
    
    <form @submit.prevent="save" class="form-layout">
      <div class="form-row">
        <div class="form-group half">
          <label for="cCode">Course Code <span class="required">*</span></label>
          <input 
            id="cCode" 
            v-model="formData.course_code" 
            type="text" 
            required 
            :disabled="isEditing" 
            placeholder="e.g. CS101"
          />
        </div>
        
        <div class="form-group half">
          <label for="cCredits">Credit Hours <span class="required">*</span></label>
          <input 
            id="cCredits" 
            v-model="formData.credit_hours" 
            type="number" 
            min="0"
            max="10"
            required 
          />
        </div>
      </div>
      
      <div class="form-group">
        <label for="cName">Course Name <span class="required">*</span></label>
        <input 
          id="cName" 
          v-model="formData.course_name" 
          type="text" 
          required 
        />
      </div>

      <div class="form-group">
        <label for="cDesc">Description</label>
        <textarea 
          id="cDesc" 
          v-model="formData.description" 
          rows="3"
        ></textarea>
      </div>
      
      <div class="form-group">
        <label for="cPrereq">Prerequisites (Hold Ctrl/Cmd to select multiple)</label>
        <select id="cPrereq" v-model="selectedPrereqs" multiple class="multiselect">
          <!-- Don't allow a course to be its own prerequisite -->
          <option 
            v-for="course in (coursesResponse?.data || []).filter((c: any) => c.course_code !== formData.course_code?.toLowerCase())" 
            :key="course.course_code" 
            :value="course.course_code"
          >
            {{ course.course_code.toUpperCase() }} - {{ course.course_name }}
          </option>
        </select>
        <small class="help-text">Selected: {{ selectedPrereqs.join(', ').toUpperCase() || 'None' }}</small>
      </div>
    </form>
    
    <template #footer>
      <button class="btn-secondary" @click="$emit('close')" :disabled="loading">Cancel</button>
      <button class="btn-primary" @click="save" :disabled="loading">
        {{ loading ? 'Saving...' : 'Save' }}
      </button>
    </template>
  </Modal>
</template>

<style scoped>
.form-layout {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-row {
  display: flex;
  gap: 16px;
}

.half {
  flex: 1;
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
.form-group select,
.form-group textarea {
  padding: 8px 12px;
  border: 1px solid var(--color-divider, #ccc);
  border-radius: 4px;
  font-family: inherit;
  width: 100%;
  box-sizing: border-box;
}

.form-group input:disabled {
  background-color: #f3f4f6;
  color: #9ca3af;
  cursor: not-allowed;
}

.multiselect {
  height: 100px;
}

.help-text {
  font-size: 0.75rem;
  color: var(--color-text-secondary, #666);
}

.error-msg {
  background-color: #fee2e2;
  color: #b91c1c;
  padding: 10px;
  border-radius: 4px;
  margin-bottom: 16px;
  font-size: 0.875rem;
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
