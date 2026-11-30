<script setup lang="ts">
import { ref, watch } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import Modal from '../common/Modal.vue'
import {
  useApiV1AccountsFacultyList,
  useApiV1AccountsFacultyCreate,
  useApiV1AccountsFacultyUpdate,
  getApiV1AccountsFacultyListQueryKey
} from '../../api/faculty/faculty'
import { useApiV1AccountsDepartmentsList } from '../../api/departments/departments'
import type { Faculty } from '../../api/model/faculty'

const props = defineProps<{
  isOpen: boolean
  facultyId?: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'saved'): void
}>()

const queryClient = useQueryClient()
const { data: facultyResponse } = useApiV1AccountsFacultyList()
const { data: deptResponse } = useApiV1AccountsDepartmentsList()
const { mutateAsync: createFaculty } = useApiV1AccountsFacultyCreate()
const { mutateAsync: updateFaculty } = useApiV1AccountsFacultyUpdate()

const isEditing = ref(false)
const formData = ref<Partial<Faculty>>({
  college_id: '',
  first_name: '',
  last_name: '',
  email: '',
  department: ''
})
const errorMsg = ref('')
const loading = ref(false)

watch(() => props.isOpen, (newVal) => {
  if (newVal) {
    errorMsg.value = ''
    if (props.facultyId) {
      isEditing.value = true
      const existing = facultyResponse.value?.data?.find((f: Faculty) => f.college_id === props.facultyId)
      if (existing) {
        formData.value = { ...existing }
      }
    } else {
      isEditing.value = false
      formData.value = { college_id: '', first_name: '', last_name: '', email: '', department: '' }
    }
  }
})

const save = async () => {
  if (!formData.value.college_id || !formData.value.first_name || !formData.value.last_name || !formData.value.email || !formData.value.department) {
    errorMsg.value = 'All fields are required.'
    return
  }

  loading.value = true
  errorMsg.value = ''
  
  try {
    if (isEditing.value) {
      await updateFaculty({ collegeId: props.facultyId!, data: formData.value as Faculty })
    } else {
      await createFaculty({ data: formData.value as Faculty })
    }
    
    queryClient.invalidateQueries({ queryKey: getApiV1AccountsFacultyListQueryKey() })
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
    :title="isEditing ? 'Edit Faculty' : 'Add Faculty'" 
    @close="$emit('close')"
  >
    <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
    
    <form @submit.prevent="save" class="form-layout">
      <div class="form-group">
        <label for="facId">College ID <span class="required">*</span></label>
        <input 
          id="facId" 
          v-model="formData.college_id" 
          type="text" 
          required 
          :disabled="isEditing" 
          placeholder="e.g. F202601"
        />
      </div>
      
      <div class="form-group">
        <label for="facFirstName">First Name <span class="required">*</span></label>
        <input 
          id="facFirstName" 
          v-model="formData.first_name" 
          type="text" 
          required 
        />
      </div>
      
      <div class="form-group">
        <label for="facLastName">Last Name <span class="required">*</span></label>
        <input 
          id="facLastName" 
          v-model="formData.last_name" 
          type="text" 
          required 
        />
      </div>

      <div class="form-group">
        <label for="facEmail">Email <span class="required">*</span></label>
        <input 
          id="facEmail" 
          v-model="formData.email" 
          type="email" 
          required 
        />
      </div>
      
      <div class="form-group">
        <label for="facDept">Department <span class="required">*</span></label>
        <select id="facDept" v-model="formData.department" required>
          <option disabled value="">Select Department</option>
          <option v-for="dept in deptResponse?.data || []" :key="dept.code" :value="dept.code">
            {{ dept.name }}
          </option>
        </select>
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


