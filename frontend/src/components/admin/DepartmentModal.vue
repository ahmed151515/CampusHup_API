<script setup lang="ts">
import { ref, watch } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import Modal from '../common/Modal.vue'
import {
  useApiV1AccountsDepartmentsList,
  useApiV1AccountsDepartmentsCreate,
  useApiV1AccountsDepartmentsUpdate,
  getApiV1AccountsDepartmentsListQueryKey
} from '../../api/departments/departments'
import type { Department } from '../../api/model/department'

const props = defineProps<{
  isOpen: boolean
  departmentCode?: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'saved'): void
}>()

const queryClient = useQueryClient()
const { data: departmentsResponse } = useApiV1AccountsDepartmentsList()
const { mutateAsync: createDepartment } = useApiV1AccountsDepartmentsCreate()
const { mutateAsync: updateDepartment } = useApiV1AccountsDepartmentsUpdate()

const isEditing = ref(false)
const formData = ref<Partial<Department>>({
  code: '',
  name: '',
  description: ''
})
const errorMsg = ref('')
const loading = ref(false)

watch(() => props.isOpen, (newVal) => {
  if (newVal) {
    errorMsg.value = ''
    if (props.departmentCode) {
      isEditing.value = true
      const existing = departmentsResponse.value?.data?.find((d: Department) => d.code === props.departmentCode)
      if (existing) {
        formData.value = { ...existing }
      }
    } else {
      isEditing.value = false
      formData.value = { code: '', name: '', description: '' }
    }
  }
})

const save = async () => {
  if (!formData.value.code || !formData.value.name) {
    errorMsg.value = 'Code and Name are required.'
    return
  }

  loading.value = true
  errorMsg.value = ''
  
  try {
    if (isEditing.value) {
      await updateDepartment({ code: props.departmentCode!, data: formData.value as Department })
    } else {
      await createDepartment({ data: formData.value as Department })
    }
    
    queryClient.invalidateQueries({ queryKey: getApiV1AccountsDepartmentsListQueryKey() })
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
    :title="isEditing ? 'Edit Department' : 'Create Department'" 
    @close="$emit('close')"
  >
    <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
    
    <form @submit.prevent="save" class="form-layout">
      <div class="form-group">
        <label for="deptCode">Code <span class="required">*</span></label>
        <input 
          id="deptCode" 
          v-model="formData.code" 
          type="text" 
          required 
          :disabled="isEditing" 
          placeholder="e.g. CS"
        />
        <small v-if="isEditing" class="help-text">Code cannot be changed after creation.</small>
      </div>
      
      <div class="form-group">
        <label for="deptName">Name <span class="required">*</span></label>
        <input 
          id="deptName" 
          v-model="formData.name" 
          type="text" 
          required 
          placeholder="e.g. Computer Science"
        />
      </div>
      
      <div class="form-group">
        <label for="deptDesc">Description</label>
        <textarea 
          id="deptDesc" 
          v-model="formData.description" 
          rows="3"
        ></textarea>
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
.form-group textarea {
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


