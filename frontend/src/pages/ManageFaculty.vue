<script setup lang="ts">
import { ref } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import { useApiV1AccountsFacultyDestroy, getApiV1AccountsFacultyListQueryKey } from '../api/faculty/faculty'
import FacultyList from '../components/admin/FacultyList.vue'
import FacultyModal from '../components/admin/FacultyModal.vue'

const isModalOpen = ref(false)
const editingId = ref('')
const queryClient = useQueryClient()
const { mutateAsync: deleteFaculty } = useApiV1AccountsFacultyDestroy()

const openModal = (id: string = '') => {
  editingId.value = id
  isModalOpen.value = true
}

const closeModal = () => {
  isModalOpen.value = false
  editingId.value = ''
}

const handleDelete = async (id: string) => {
  if (confirm(`Are you sure you want to deactivate faculty ${id}?`)) {
    try {
      await deleteFaculty({ collegeId: id })
      queryClient.invalidateQueries({ queryKey: getApiV1AccountsFacultyListQueryKey() })
    } catch (err) {
      console.error('Failed to deactivate faculty', err)
      alert('Failed to deactivate faculty.')
    }
  }
}
</script>

<template>
  <div class="page-container">
    <header class="page-header">
      <h1 class="page-title">Manage Faculty</h1>
      <p class="page-subtitle">Add, edit, and remove faculty members</p>
    </header>
    
    <div class="content-card">
      <FacultyList @edit="openModal" @delete="handleDelete" />
    </div>

    <FacultyModal 
      :isOpen="isModalOpen" 
      :facultyId="editingId"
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




