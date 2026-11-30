<script setup lang="ts">
import { ref } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import { useApiV1AccountsStudentsDestroy, getApiV1AccountsStudentsListQueryKey } from '../api/students/students'
import StudentList from '../components/admin/StudentList.vue'
import StudentModal from '../components/admin/StudentModal.vue'

const isModalOpen = ref(false)
const editingId = ref('')
const queryClient = useQueryClient()
const { mutateAsync: deleteStudent } = useApiV1AccountsStudentsDestroy()

const openModal = (id: string = '') => {
  editingId.value = id
  isModalOpen.value = true
}

const closeModal = () => {
  isModalOpen.value = false
  editingId.value = ''
}

const handleDelete = async (id: string) => {
  if (confirm(`Are you sure you want to deactivate student ${id}?`)) {
    try {
      await deleteStudent({ collegeId: id })
      queryClient.invalidateQueries({ queryKey: getApiV1AccountsStudentsListQueryKey() })
    } catch (err) {
      console.error('Failed to deactivate student', err)
      alert('Failed to deactivate student.')
    }
  }
}
</script>

<template>
  <div class="page-container">
    <header class="page-header">
      <h1 class="page-title">Manage Students</h1>
      <p class="page-subtitle">Register, edit, and remove students</p>
    </header>
    
    <div class="content-card">
      <StudentList @edit="openModal" @delete="handleDelete" />
    </div>

    <StudentModal 
      :isOpen="isModalOpen" 
      :studentId="editingId"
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




