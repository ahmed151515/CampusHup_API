<script setup lang="ts">
import { computed } from 'vue'
import { useApiV1AccountsStudentsList } from '../../api/students/students'
import { useApiV1AccountsFacultyList } from '../../api/faculty/faculty'
import { useApiV1AccountsDepartmentsList } from '../../api/departments/departments'
import { useApiV1CoursesList } from '../../api/courses/courses'

const { data: students, isLoading: loadingStudents } = useApiV1AccountsStudentsList()
const { data: faculty, isLoading: loadingFaculty } = useApiV1AccountsFacultyList()
const { data: departments, isLoading: loadingDepartments } = useApiV1AccountsDepartmentsList()
const { data: courses, isLoading: loadingCourses } = useApiV1CoursesList()

const isLoading = computed(() => 
  loadingStudents.value || loadingFaculty.value || loadingDepartments.value || loadingCourses.value
)
</script>

<template>
  <div class="metrics-grid">
    <div class="metric-card">
      <div class="metric-title">Total Students</div>
      <div v-if="isLoading" class="metric-value loading">...</div>
      <div v-else class="metric-value">{{ students?.data?.length || 0 }}</div>
    </div>
    
    <div class="metric-card">
      <div class="metric-title">Total Faculty</div>
      <div v-if="isLoading" class="metric-value loading">...</div>
      <div v-else class="metric-value">{{ faculty?.data?.length || 0 }}</div>
    </div>
    
    <div class="metric-card">
      <div class="metric-title">Departments</div>
      <div v-if="isLoading" class="metric-value loading">...</div>
      <div v-else class="metric-value">{{ departments?.data?.length || 0 }}</div>
    </div>
    
    <div class="metric-card">
      <div class="metric-title">Courses</div>
      <div v-if="isLoading" class="metric-value loading">...</div>
      <div v-else class="metric-value">{{ courses?.data?.length || 0 }}</div>
    </div>
  </div>
</template>

<style scoped>
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-lg, 24px);
  margin-bottom: var(--spacing-xl, 32px);
}

.metric-card {
  background: var(--color-neutral-bg, #fff);
  padding: 24px;
  border-radius: var(--rounded-lg, 8px);
  border: 1px solid var(--color-divider, #eee);
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-title {
  color: var(--color-text-secondary, #666);
  font-size: 0.875rem;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.metric-value {
  color: var(--color-primary, #0056b3);
  font-size: 2.5rem;
  font-weight: 700;
  line-height: 1;
}

.metric-value.loading {
  color: var(--color-text-disabled, #ccc);
}
</style>
