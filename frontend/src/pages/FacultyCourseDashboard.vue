<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useApiV1CoursesRetrieve } from '../api/courses/courses'
import { useApiV1ContentsList } from '../api/contents/contents'
import { useApiV1QuizList } from '../api/quizzes/quizzes'
import { useApiV1AssignmentsList } from '../api/assignments/assignments'
import StatWidget from '../components/faculty/StatWidget.vue'
import type { Course, Material, QuizList, Assignment } from '../api/model'

const route = useRoute()
const router = useRouter()

const courseCode = computed(() => ((route.params.courseCode as string) || '').toLowerCase())

// API Queries
const { data: courseResponse, isLoading: isCourseLoading, isError: isCourseError } = useApiV1CoursesRetrieve(courseCode)
const { data: materialsResponse } = useApiV1ContentsList(courseCode)
const { data: quizzesResponse } = useApiV1QuizList(courseCode)
const { data: assignmentsResponse } = useApiV1AssignmentsList(courseCode)

const course = computed(() => (courseResponse?.value?.data as Course | undefined))
const materials = computed(() => (materialsResponse?.value?.data as Material[] | undefined) || [])
const quizzes = computed(() => (quizzesResponse?.value?.data as QuizList[] | undefined) || [])
const assignments = computed(() => (assignmentsResponse?.value?.data as Assignment[] | undefined) || [])

const latestMaterial = computed(() => {
  if (materials.value.length === 0) return null
  return materials.value[0]
})

const navigateTo = (path: string) => {
  router.push(path)
}
</script>

<template>
  <div class="course-dashboard-v2">
    <!-- Breadcrumb Bar -->
    <nav class="breadcrumb-bar" aria-label="Breadcrumb">
      <router-link to="/faculty/dashboard" class="bc-link">Dashboard</router-link>
      <span class="bc-sep">/</span>
      <router-link to="/faculty/courses" class="bc-link">My Courses</router-link>
      <span class="bc-sep">/</span>
      <span class="bc-current">{{ course?.course_code?.toUpperCase() || courseCode.toUpperCase() }}</span>
    </nav>

    <!-- Loading State -->
    <div v-if="isCourseLoading" class="loading-state">
      <div class="spinner"></div>
      <p>Loading course dashboard...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="isCourseError || !course" class="error-banner">
      <h3>Course Not Found</h3>
      <p>The requested course "{{ courseCode }}" was not found or you are not authorized to access it.</p>
      <button class="btn-back" @click="router.push('/faculty/courses')">Back to Courses</button>
    </div>

    <!-- Content Area -->
    <div v-else class="dashboard-body">
      <!-- Course Hero Header (_v2 Style) -->
      <header class="course-hero">
        <div class="hero-main">
          <div class="tag-row">
            <span class="course-code-tag">{{ course.course_code.toUpperCase() }}</span>
            <span v-if="(course as any).department" class="dept-tag">Dept: {{ (course as any).department }}</span>
            <span class="credit-tag">{{ course.credit_hours }} Credit Hours</span>
          </div>

          <h1 class="course-title">{{ course.course_name }}</h1>
          <p class="course-description">
            {{ course.description || 'Instructional workspace and course management hub.' }}
          </p>
        </div>

        <div class="hero-actions">
          <button 
            class="btn-primary" 
            @click="navigateTo(`/faculty/courses/${courseCode}/materials`)"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="12" y1="18" x2="12" y2="12"></line><line x1="9" y1="15" x2="15" y2="15"></line></svg>
            <span>Upload Material</span>
          </button>
          <button 
            class="btn-secondary" 
            @click="navigateTo(`/faculty/courses/${courseCode}/quizzes/create`)"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="16"></line><line x1="8" y1="12" x2="16" y2="12"></line></svg>
            <span>Create Quiz</span>
          </button>
        </div>
      </header>

      <!-- Key Metrics Row -->
      <section class="metrics-row">
        <StatWidget 
          title="Course Materials" 
          :value="materials.length" 
          :subtitle="latestMaterial ? `Latest: ${latestMaterial.title}` : 'No materials uploaded'"
          variant="primary"
          :clickable="true"
          @click="navigateTo(`/faculty/courses/${courseCode}/materials`)"
        >
          <template #icon>
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
          </template>
        </StatWidget>

        <StatWidget 
          title="Active Quizzes" 
          :value="quizzes.length" 
          :subtitle="quizzes.length > 0 ? `${quizzes.reduce((acc, q) => acc + (q.question_count || 0), 0)} total questions` : 'No quizzes created'"
          variant="accent"
          :clickable="true"
          @click="navigateTo(`/faculty/courses/${courseCode}/quizzes`)"
        >
          <template #icon>
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
          </template>
        </StatWidget>

        <StatWidget 
          title="Assignments" 
          :value="assignments.length" 
          :subtitle="assignments.length > 0 ? 'Course coursework' : 'No assignments yet'"
          variant="success"
          :clickable="true"
          @click="navigateTo(`/faculty/courses/${courseCode}/assignments`)"
        >
          <template #icon>
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect width="8" height="4" x="8" y="2" rx="1" ry="1"></rect></svg>
          </template>
        </StatWidget>
      </section>

      <!-- Interactive Bento Module Navigation Grid -->
      <section class="modules-section">
        <h2 class="section-title">Instruction Modules & Shortcuts</h2>
        
        <div class="bento-grid">
          <!-- Materials Module Card -->
          <div 
            class="bento-card" 
            @click="navigateTo(`/faculty/courses/${courseCode}/materials`)"
          >
            <div class="bento-header">
              <div class="icon-bubble bubble-primary">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
              </div>
              <span class="arrow-indicator">&rarr;</span>
            </div>
            <h3 class="bento-title">Course Materials</h3>
            <p class="bento-desc">Upload, manage, and distribute lecture PDFs, slides, and reference notes for students.</p>
            <div class="bento-footer">
              <span class="meta-tag">{{ materials.length }} PDF Documents</span>
            </div>
          </div>

          <!-- Quizzes Module Card -->
          <div 
            class="bento-card" 
            @click="navigateTo(`/faculty/courses/${courseCode}/quizzes`)"
          >
            <div class="bento-header">
              <div class="icon-bubble bubble-accent">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
              </div>
              <span class="arrow-indicator">&rarr;</span>
            </div>
            <h3 class="bento-title">Manage Quizzes</h3>
            <p class="bento-desc">Build interactive MCQ and essay assessments with custom time limits and point weights.</p>
            <div class="bento-footer">
              <span class="meta-tag">{{ quizzes.length }} Quizzes Configured</span>
            </div>
          </div>

          <!-- Course Assignments Module Card -->
          <div 
            class="bento-card"
            @click="navigateTo(`/admin/courses/${courseCode}/assignments`)"
          >
            <div class="bento-header">
              <div class="icon-bubble bubble-success">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect width="8" height="4" x="8" y="2" rx="1" ry="1"></rect></svg>
              </div>
              <span class="arrow-indicator">&rarr;</span>
            </div>
            <h3 class="bento-title">Course Assignments</h3>
            <p class="bento-desc">Create and oversee assignment deadlines, descriptions, and student submission files.</p>
            <div class="bento-footer">
              <span class="meta-tag">{{ assignments.length }} Assignments</span>
            </div>
          </div>

          <!-- Attendance Tracking (Unwired indicator per Constitution Rule II) -->
          <div class="bento-card disabled-card" title="Attendance session tracking integration is pending">
            <div class="bento-header">
              <div class="icon-bubble bubble-neutral">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2v4"></path><path d="M16 2v4"></path><rect width="18" height="18" x="3" y="4" rx="2"></rect><path d="M3 10h18"></path><path d="m9 16 2 2 4-4"></path></svg>
              </div>
              <span class="unwired-badge">Pending Integration</span>
            </div>
            <h3 class="bento-title">Attendance Tracking</h3>
            <p class="bento-desc">Launch QR-based attendance check-ins and review student lecture presence logs.</p>
            <div class="bento-footer">
              <span class="meta-tag">Session Tracking</span>
            </div>
          </div>

          <!-- Student Roster (Unwired indicator per Constitution Rule II) -->
          <div class="bento-card disabled-card" title="Roster management integration is pending">
            <div class="bento-header">
              <div class="icon-bubble bubble-neutral">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M22 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>
              </div>
              <span class="unwired-badge">Pending Integration</span>
            </div>
            <h3 class="bento-title">Enrolled Students</h3>
            <p class="bento-desc">Inspect registered student roster, contact information, and academic eligibility.</p>
            <div class="bento-footer">
              <span class="meta-tag">Student Directory</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.course-dashboard-v2 {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.breadcrumb-bar {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  font-size: 14px;
  color: var(--color-text-secondary);
}

.bc-link {
  color: var(--color-primary);
  text-decoration: none;
  font-weight: 500;
}

.bc-link:hover {
  text-decoration: underline;
}

.bc-sep {
  color: var(--color-divider);
}

.bc-current {
  font-weight: 600;
  color: var(--color-text-primary);
}

.dashboard-body {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

.course-hero {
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

.hero-main {
  max-width: 680px;
}

.tag-row {
  display: flex;
  gap: var(--spacing-xs);
  align-items: center;
  margin-bottom: var(--spacing-sm);
  flex-wrap: wrap;
}

.course-code-tag {
  font-family: var(--font-family-display, 'Inter', sans-serif);
  font-size: 13px;
  font-weight: 700;
  background-color: var(--color-primary-dark);
  color: var(--color-neutral-surface);
  padding: 3px 10px;
  border-radius: var(--rounded-sm);
  letter-spacing: 0.5px;
}

.dept-tag, .credit-tag {
  font-size: 12px;
  font-weight: 600;
  background-color: var(--color-neutral-surface-variant);
  color: var(--color-text-secondary);
  padding: 3px 10px;
  border-radius: var(--rounded-sm);
}

.course-title {
  margin: 0 0 var(--spacing-xs) 0;
  font-size: 28px;
  font-weight: 700;
  color: var(--color-text-primary);
  font-family: var(--font-family-display, 'Inter', sans-serif);
  line-height: 1.2;
}

.course-description {
  margin: 0;
  font-size: 15px;
  color: var(--color-text-secondary);
  line-height: 1.5;
}

.hero-actions {
  display: flex;
  gap: var(--spacing-sm);
  flex-wrap: wrap;
}

.btn-primary {
  padding: 10px 18px;
  background-color: var(--color-primary);
  color: var(--color-neutral-surface);
  border: none;
  border-radius: var(--rounded-md);
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-primary:hover {
  background-color: var(--color-primary-dark);
}

.btn-secondary {
  padding: 10px 18px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-text-primary);
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary:hover {
  background-color: var(--color-neutral-surface-variant);
  border-color: var(--color-primary-light);
  color: var(--color-primary);
}

.metrics-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--spacing-lg);
}

.modules-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.section-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.bento-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--spacing-lg);
}

.bento-card {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
}

.bento-card:not(.disabled-card):hover {
  border-color: var(--color-primary);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(0, 109, 119, 0.08);
}

.bento-card.disabled-card {
  cursor: not-allowed;
  opacity: 0.7;
  background-color: var(--color-neutral-surface-variant);
}

.bento-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-md);
}

.icon-bubble {
  width: 48px;
  height: 48px;
  border-radius: var(--rounded-md);
  display: flex;
  align-items: center;
  justify-content: center;
}

.bubble-primary {
  background-color: var(--color-primary-light);
  color: var(--color-primary-dark);
}

.bubble-accent {
  background-color: var(--color-accent-light);
  color: var(--color-primary-dark);
}

.bubble-success {
  background-color: #D1FAE5;
  color: var(--color-success);
}

.bubble-neutral {
  background-color: var(--color-divider);
  color: var(--color-text-secondary);
}

.arrow-indicator {
  font-size: 20px;
  color: var(--color-text-secondary);
  transition: transform 0.2s, color 0.2s;
}

.bento-card:hover .arrow-indicator {
  transform: translateX(4px);
  color: var(--color-primary);
}

.unwired-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: var(--rounded-sm);
  background-color: #FEF3C7;
  color: #92400E;
}

.bento-title {
  margin: 0 0 var(--spacing-xs) 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.bento-desc {
  margin: 0 0 var(--spacing-md) 0;
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.4;
  flex-grow: 1;
}

.bento-footer {
  border-top: 1px solid var(--color-neutral-surface-variant);
  padding-top: var(--spacing-sm);
}

.meta-tag {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-secondary);
}

.loading-state, .error-banner {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-xl);
  text-align: center;
}

.btn-back {
  margin-top: var(--spacing-md);
  padding: 8px 16px;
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
