<script setup lang="ts">
import { ref } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'
import { useApiV1CoursesPartialUpdate, getApiV1CoursesListQueryKey } from '../api/courses/courses'
import CourseList from '../components/admin/CourseList.vue'
import CourseModal from '../components/admin/CourseModal.vue'

const isModalOpen = ref(false)
const editingCode = ref('')
const queryClient = useQueryClient()
const { mutateAsync: updateCourse } = useApiV1CoursesPartialUpdate()

const openModal = (code: string = '') => {
  editingCode.value = code
  isModalOpen.value = true
}

const closeModal = () => {
  isModalOpen.value = false
  editingCode.value = ''
}

const handleDelete = async (code: string) => {
  if (confirm(`Are you sure you want to deactivate course ${code}?`)) {
    try {
      await updateCourse({ courseCode: code, data: { is_active: false } })
      queryClient.invalidateQueries({ queryKey: getApiV1CoursesListQueryKey() })
    } catch (err) {
      console.error('Failed to deactivate course', err)
      alert('Failed to deactivate course.')
    }
  }
}
</script>

<template>
  <div class="page-container">
    <header class="page-header">
      <h1 class="page-title">Manage Courses</h1>
      <p class="page-subtitle">Add, edit, and remove academic courses</p>
    </header>
    
    <div class="content-card">
      <CourseList @edit="openModal" @delete="handleDelete" />
    </div>

    <CourseModal 
      :isOpen="isModalOpen" 
      :courseCode="editingCode"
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




