<script setup lang="ts">
import { ref, watch } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import Modal from '../common/Modal.vue'
import {
  useApiV1AccountsStudentsList,
  useApiV1AccountsStudentsCreate,
  useApiV1AccountsStudentsUpdate,
  getApiV1AccountsStudentsListQueryKey
} from '../../api/students/students'
import { useApiV1AccountsDepartmentsList } from '../../api/departments/departments'
import type { Student } from '../../api/model/student'

const props = defineProps<{
  isOpen: boolean
  studentId?: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'saved'): void
}>()

const queryClient = useQueryClient()
const { data: studentsResponse } = useApiV1AccountsStudentsList()
const { data: deptResponse } = useApiV1AccountsDepartmentsList()
const { mutateAsync: createStudent } = useApiV1AccountsStudentsCreate()
const { mutateAsync: updateStudent } = useApiV1AccountsStudentsUpdate()

const isEditing = ref(false)
const formData = ref<Partial<Student>>({
  college_id: '',
  first_name: '',
  last_name: '',
  email: '',
  department: '',
  student_profile: {
    join_date_year: new Date().getFullYear(),
    curriculum: null,
    gpa: '0.00'
  } as any
})
const errorMsg = ref('')
const loading = ref(false)

watch(() => props.isOpen, (newVal) => {
  if (newVal) {
    errorMsg.value = ''
    if (props.studentId) {
      isEditing.value = true
      const existing = studentsResponse.value?.data?.find((s: Student) => s.college_id === props.studentId)
      if (existing) {
        formData.value = JSON.parse(JSON.stringify(existing))
        if (!formData.value.student_profile) {
          formData.value.student_profile = { join_date_year: new Date().getFullYear() } as any
        }
      }
    } else {
      isEditing.value = false
      formData.value = { 
        college_id: '', 
        first_name: '', 
        last_name: '', 
        email: '', 
        department: '',
        student_profile: {
          join_date_year: new Date().getFullYear(),
          curriculum: null
        } as any
      }
    }
  }
})

const save = async () => {
  if (!formData.value.college_id || !formData.value.first_name || !formData.value.last_name || !formData.value.email || !formData.value.department || !formData.value.student_profile?.join_date_year) {
    errorMsg.value = 'All required fields must be filled.'
    return
  }

  loading.value = true
  errorMsg.value = ''
  
  try {
    if (isEditing.value) {
      await updateStudent({ collegeId: props.studentId!, data: formData.value as Student })
    } else {
      await createStudent({ data: formData.value as Student })
    }
    
    queryClient.invalidateQueries({ queryKey: getApiV1AccountsStudentsListQueryKey() })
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
    :title="isEditing ? 'Edit Student' : 'Register Student'" 
    @close="$emit('close')"
  >
    <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
    
    <form @submit.prevent="save" class="form-layout">
      <div class="form-group">
        <label for="stuId">College ID <span class="required">*</span></label>
        <input 
          id="stuId" 
          v-model="formData.college_id" 
          type="text" 
          required 
          :disabled="isEditing" 
          placeholder="e.g. 202603001"
        />
      </div>
      
      <div class="form-row">
        <div class="form-group half">
          <label for="stuFirstName">First Name <span class="required">*</span></label>
          <input 
            id="stuFirstName" 
            v-model="formData.first_name" 
            type="text" 
            required 
          />
        </div>
        
        <div class="form-group half">
          <label for="stuLastName">Last Name <span class="required">*</span></label>
          <input 
            id="stuLastName" 
            v-model="formData.last_name" 
            type="text" 
            required 
          />
        </div>
      </div>

      <div class="form-group">
        <label for="stuEmail">Email <span class="required">*</span></label>
        <input 
          id="stuEmail" 
          v-model="formData.email" 
          type="email" 
          required 
        />
      </div>
      
      <div class="form-row">
        <div class="form-group half">
          <label for="stuDept">Department <span class="required">*</span></label>
          <select id="stuDept" v-model="formData.department" required>
            <option disabled value="">Select Department</option>
            <option v-for="dept in deptResponse?.data || []" :key="dept.code" :value="dept.code">
              {{ dept.name }}
            </option>
          </select>
        </div>
        
        <div class="form-group half" v-if="formData.student_profile">
          <label for="stuJoinYear">Join Year <span class="required">*</span></label>
          <input 
            id="stuJoinYear" 
            v-model="formData.student_profile.join_date_year" 
            type="number" 
            min="2000"
            max="2100"
            required 
          />
        </div>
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
.form-group select {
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


