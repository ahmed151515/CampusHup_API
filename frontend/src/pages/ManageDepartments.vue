<script setup lang="ts">
import { ref } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import { useApiV1AccountsDepartmentsDestroy, getApiV1AccountsDepartmentsListQueryKey } from '../api/departments/departments'
import DepartmentList from '../components/admin/DepartmentList.vue'
import DepartmentModal from '../components/admin/DepartmentModal.vue'

const isModalOpen = ref(false)
const editingCode = ref('')
const queryClient = useQueryClient()
const { mutateAsync: deleteDepartment } = useApiV1AccountsDepartmentsDestroy()

const openModal = (code: string = '') => {
  editingCode.value = code
  isModalOpen.value = true
}

const closeModal = () => {
  isModalOpen.value = false
  editingCode.value = ''
}

const handleDelete = async (code: string) => {
  if (confirm(`Are you sure you want to delete department ${code}?`)) {
    try {
      await deleteDepartment({ code: code })
      queryClient.invalidateQueries({ queryKey: getApiV1AccountsDepartmentsListQueryKey() })
    } catch (err) {
      console.error('Failed to delete department', err)
      alert('Failed to delete department. Related entities might exist.')
    }
  }
}
</script>

<template>
  <div class="page-container">
    <header class="page-header">
      <h1 class="page-title">Manage Departments</h1>
      <p class="page-subtitle">Add, edit, and remove academic departments</p>
    </header>
    
    <div class="content-card">
      <DepartmentList @edit="openModal" @delete="handleDelete" />
    </div>

    <DepartmentModal 
      :isOpen="isModalOpen" 
      :departmentCode="editingCode"
      @close="closeModal"
    />
  </div>
</template>

<style scoped>
.page-container {
  max-width: 1200px;
  margin: 0 auto;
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

.content-card {
  background: var(--color-neutral-bg, #fff);
  padding: 24px;
  border-radius: var(--rounded-lg, 8px);
  border: 1px solid var(--color-divider, #eee);
  box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}
</style>




