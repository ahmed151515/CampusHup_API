<script setup lang="ts">
import { ref, computed } from 'vue'
import { useApiV1CoursesList } from '../api/courses/courses'
import CourseCard from '../components/faculty/CourseCard.vue'
import type { Course } from '../api/model'

const searchQuery = ref('')
const selectedDept = ref('')

const { data: coursesResponse, isLoading, isError } = useApiV1CoursesList()
const courses = computed(() => (coursesResponse?.value?.data as Course[] | undefined) || [])

const departments = computed(() => {
  const depts = new Set<string>()
  courses.value.forEach(c => {
    const d = (c as any).department
    if (d) depts.add(d)
  })
  return Array.from(depts)
})

const filteredCourses = computed(() => {
  return courses.value.filter(c => {
    const matchesSearch = !searchQuery.value || 
      c.course_name.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      c.course_code.toLowerCase().includes(searchQuery.value.toLowerCase())
    const matchesDept = !selectedDept.value || (c as any).department === selectedDept.value
    return matchesSearch && matchesDept
  })
})
</script>

<template>
  <div class="faculty-courses-page">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">My Assigned Courses</h1>
        <p class="page-subtitle">Manage curriculum, materials, and quizzes for all your active course sections.</p>
      </div>
      <div class="header-badge">
        <span class="count-pill">{{ filteredCourses.length }} of {{ courses.length }} Courses</span>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="filter-bar">
      <div class="search-input-group">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="search-icon"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
        <input 
          v-model="searchQuery" 
          type="text" 
          placeholder="Search by course code or title..." 
          class="search-field"
        />
        <button v-if="searchQuery" class="btn-clear" @click="searchQuery = ''">&times;</button>
      </div>

      <div v-if="departments.length > 1" class="dept-filter">
        <select v-model="selectedDept" class="filter-select">
          <option value="">All Departments</option>
          <option v-for="dept in departments" :key="dept" :value="dept">{{ dept }}</option>
        </select>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading-container">
      <div class="spinner"></div>
      <p>Fetching courses...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="isError" class="error-container">
      <p>Failed to load courses. Please refresh.</p>
    </div>

    <!-- Empty Search State -->
    <div v-else-if="filteredCourses.length === 0 && courses.length > 0" class="empty-search">
      <p>No courses match your filter "{{ searchQuery }}".</p>
      <button class="btn-reset" @click="searchQuery = ''; selectedDept = ''">Reset Filters</button>
    </div>

    <!-- No Assigned Courses State -->
    <div v-else-if="courses.length === 0" class="empty-state">
      <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" class="empty-icon"><path d="M22 10v6M2 10l10-5 10 5-10 5z"></path><path d="M6 12v5c3 3 9 3 12 0v-5"></path></svg>
      <h3>No Assigned Courses</h3>
      <p>You have not been assigned to any course sections for the current academic cycle.</p>
    </div>

    <!-- Courses Grid -->
    <div v-else class="courses-grid">
      <CourseCard 
        v-for="course in filteredCourses" 
        :key="course.course_code" 
        :course="course" 
      />
    </div>
  </div>
</template>

<style scoped>
.faculty-courses-page {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: var(--spacing-md);
}

.page-title {
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  color: var(--color-text-primary);
  font-family: var(--font-family-display, 'Inter', sans-serif);
}

.page-subtitle {
  margin: var(--spacing-xs) 0 0 0;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.count-pill {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
  padding: 4px 12px;
  border-radius: var(--rounded-full);
  font-size: 13px;
  font-weight: 600;
}

.filter-bar {
  display: flex;
  gap: var(--spacing-md);
  flex-wrap: wrap;
}

.search-input-group {
  flex: 1;
  min-width: 280px;
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 12px;
  color: var(--color-text-secondary);
  pointer-events: none;
}

.search-field {
  width: 100%;
  padding: 10px 36px 10px 38px;
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-size: 14px;
  color: var(--color-text-primary);
  transition: border-color 0.2s;
}

.search-field:focus {
  outline: none;
  border-color: var(--color-primary);
}

.btn-clear {
  position: absolute;
  right: 12px;
  background: none;
  border: none;
  font-size: 18px;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.filter-select {
  padding: 10px 16px;
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  font-size: 14px;
  color: var(--color-text-primary);
  cursor: pointer;
}

.filter-select:focus {
  outline: none;
  border-color: var(--color-primary);
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--spacing-lg);
}

.loading-container, .error-container, .empty-search, .empty-state {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  text-align: center;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.empty-icon {
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-md);
}

.empty-state h3 {
  margin: 0 0 var(--spacing-xs) 0;
  color: var(--color-text-primary);
}

.empty-state p {
  margin: 0;
  color: var(--color-text-secondary);
  max-width: 420px;
}

.btn-reset {
  margin-top: var(--spacing-sm);
  padding: 6px 14px;
  background-color: var(--color-primary);
  color: white;
  border: none;
  border-radius: var(--rounded-md);
  cursor: pointer;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid var(--color-divider);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin: 0 auto var(--spacing-sm) auto;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
