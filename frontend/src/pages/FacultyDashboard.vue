<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useApiV1AccountsMeRetrieve } from '../api/me/me'
import { useApiV1CoursesList } from '../api/courses/courses'
import StatWidget from '../components/faculty/StatWidget.vue'
import CourseCard from '../components/faculty/CourseCard.vue'
import type { Course, Faculty } from '../api/model'

const router = useRouter()

// Data Queries
const { data: meResponse } = useApiV1AccountsMeRetrieve()
const { data: coursesResponse, isLoading: isCoursesLoading, isError: isCoursesError } = useApiV1CoursesList()

const facultyUser = computed(() => (meResponse?.value?.data as Faculty | undefined))
const assignedCourses = computed(() => (coursesResponse?.value?.data as Course[] | undefined) || [])

const totalCreditHours = computed(() => {
  return assignedCourses.value.reduce((acc, c) => acc + (c.credit_hours || 0), 0)
})

const facultyFullName = computed(() => {
  if (!facultyUser.value) return 'Faculty Member'
  return `${facultyUser.value.first_name || ''} ${facultyUser.value.last_name || ''}`.trim() || 'Faculty Member'
})

const facultyDept = computed(() => facultyUser.value?.department || 'Academic Affairs')
const facultyCollegeId = computed(() => facultyUser.value?.college_id || '')
</script>

<template>
  <div class="faculty-dashboard">
    <!-- Hero Welcome Banner -->
    <header class="dashboard-hero">
      <div class="hero-content">
        <div class="avatar-badge">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1-2.5-2.5Z"></path><path d="M6 6h10"></path><path d="M6 10h10"></path></svg>
        </div>
        <div class="hero-text">
          <div class="hero-top">
            <span class="role-tag">Faculty Portal</span>
            <span v-if="facultyCollegeId" class="id-tag">ID: {{ facultyCollegeId }}</span>
          </div>
          <h1 class="hero-title">Welcome back, {{ facultyFullName }}</h1>
          <p class="hero-subtitle">
            Department of {{ facultyDept }} &bull; Semester Instruction Command Center
          </p>
        </div>
      </div>

      <div class="hero-actions">
        <button class="btn-hero-action" @click="router.push('/faculty/courses')">
          <span>View All Courses</span>
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"></path></svg>
        </button>
      </div>
    </header>

    <!-- Metrics Row -->
    <section class="metrics-grid">
      <StatWidget 
        title="Assigned Courses"
        :value="assignedCourses.length"
        subtitle="Active course sections"
        variant="primary"
        :clickable="true"
        @click="router.push('/faculty/courses')"
      >
        <template #icon>
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"></path><path d="M6 12v5c3 3 9 3 12 0v-5"></path></svg>
        </template>
      </StatWidget>

      <StatWidget 
        title="Total Teaching Load"
        :value="`${totalCreditHours} hrs`"
        subtitle="Weekly credit weight"
        variant="accent"
      >
        <template #icon>
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
        </template>
      </StatWidget>

      <StatWidget 
        title="Active Department"
        :value="facultyDept"
        subtitle="Primary academic unit"
        variant="success"
      >
        <template #icon>
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="16" height="20" x="4" y="2" rx="2" ry="2"></rect><path d="M9 22v-4h6v4"></path><path d="M8 6h.01"></path><path d="M16 6h.01"></path><path d="M12 6h.01"></path><path d="M12 10h.01"></path><path d="M12 14h.01"></path><path d="M16 10h.01"></path><path d="M16 14h.01"></path><path d="M8 10h.01"></path><path d="M8 14h.01"></path></svg>
        </template>
      </StatWidget>
    </section>

    <!-- Courses Section -->
    <section class="dashboard-section">
      <div class="section-header">
        <div class="header-titles">
          <h2 class="section-title">My Assigned Courses</h2>
          <p class="section-subtitle">Select a course to manage instructional materials, quizzes, and assessments.</p>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="isCoursesLoading" class="loading-state">
        <div class="spinner"></div>
        <p>Loading assigned courses...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="isCoursesError" class="error-banner">
        <p>Failed to load course assignments. Please refresh or contact support.</p>
      </div>

      <!-- Empty State -->
      <div v-else-if="assignedCourses.length === 0" class="empty-card">
        <div class="empty-icon">
          <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"></path><path d="M6 12v5c3 3 9 3 12 0v-5"></path></svg>
        </div>
        <h3 class="empty-title">No Courses Assigned Yet</h3>
        <p class="empty-desc">
          You currently have no course sections mapped to your faculty profile. Please contact your department administrator to establish your course assignments.
        </p>
      </div>

      <!-- Courses Grid -->
      <div v-else class="courses-grid">
        <CourseCard 
          v-for="course in assignedCourses" 
          :key="course.course_code" 
          :course="course" 
        />
      </div>
    </section>
  </div>
</template>

<style scoped>
.faculty-dashboard {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

.dashboard-hero {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--spacing-lg);
}

.hero-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.avatar-badge {
  width: 64px;
  height: 64px;
  border-radius: var(--rounded-lg);
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.hero-top {
  display: flex;
  gap: var(--spacing-xs);
  align-items: center;
  margin-bottom: var(--spacing-xs);
}

.role-tag {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  background-color: var(--color-primary-dark);
  color: var(--color-neutral-surface);
  padding: 2px 8px;
  border-radius: var(--rounded-sm);
}

.id-tag {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-secondary);
}

.hero-title {
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  color: var(--color-text-primary);
  font-family: var(--font-family-display, 'Inter', sans-serif);
}

.hero-subtitle {
  margin: var(--spacing-xs) 0 0 0;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.btn-hero-action {
  padding: 10px 18px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-primary);
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-hero-action:hover {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
  border-color: var(--color-primary);
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--spacing-lg);
}

.dashboard-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.section-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.section-subtitle {
  margin: var(--spacing-xs) 0 0 0;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--spacing-lg);
}

.loading-state, .error-banner, .empty-card {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  text-align: center;
}

.empty-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--spacing-xl) var(--spacing-lg);
}

.empty-icon {
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-md);
}

.empty-title {
  margin: 0 0 var(--spacing-xs) 0;
  font-size: 18px;
  color: var(--color-text-primary);
}

.empty-desc {
  max-width: 480px;
  margin: 0;
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.5;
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
