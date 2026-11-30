<script setup lang="ts">
import { useRouter } from 'vue-router'
import type { Course } from '../../api/model'

const props = defineProps<{
  course: Course
}>()

const router = useRouter()

const navigateTo = (path: string) => {
  router.push(path)
}
</script>

<template>
  <div class="course-card">
    <div class="card-header">
      <div class="code-badge-group">
        <span class="course-code-badge">{{ course.course_code.toUpperCase() }}</span>
        <span v-if="(course as any).department" class="dept-badge">{{ (course as any).department }}</span>
      </div>
      <span class="credit-pill">{{ course.credit_hours }} Credits</span>
    </div>

    <div class="card-body">
      <h3 class="course-title">{{ course.course_name }}</h3>
      <p class="course-desc">
        {{ course.description || 'No course syllabus description provided.' }}
      </p>
    </div>

    <div class="card-actions">
      <button 
        class="btn-primary-action"
        @click="navigateTo(`/faculty/courses/${course.course_code}`)"
      >
        <span>Open Dashboard</span>
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg>
      </button>

      <div class="quick-links">
        <button 
          class="quick-btn" 
          title="Manage Course Materials"
          @click="navigateTo(`/faculty/courses/${course.course_code}/materials`)"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
          <span>Materials</span>
        </button>
        <button 
          class="quick-btn" 
          title="Manage Quizzes"
          @click="navigateTo(`/faculty/courses/${course.course_code}/quizzes`)"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
          <span>Quizzes</span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.course-card {
  background-color: var(--color-neutral-surface);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-lg);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: all 0.2s ease-in-out;
}

.course-card:hover {
  border-color: var(--color-primary-light);
  box-shadow: 0 6px 18px rgba(0, 109, 119, 0.06);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-md);
}

.code-badge-group {
  display: flex;
  gap: var(--spacing-xs);
  align-items: center;
}

.course-code-badge {
  font-family: var(--font-family-display, 'Inter', sans-serif);
  font-size: 12px;
  font-weight: 700;
  color: var(--color-primary-dark);
  background-color: var(--color-primary-light);
  padding: 3px 8px;
  border-radius: var(--rounded-sm);
  letter-spacing: 0.5px;
}

.dept-badge {
  font-size: 11px;
  font-weight: 600;
  color: var(--color-text-secondary);
  background-color: var(--color-neutral-surface-variant);
  padding: 3px 8px;
  border-radius: var(--rounded-sm);
}

.credit-pill {
  font-size: 12px;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.card-body {
  margin-bottom: var(--spacing-lg);
  flex-grow: 1;
}

.course-title {
  margin: 0 0 var(--spacing-xs) 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text-primary);
  line-height: 1.3;
}

.course-desc {
  margin: 0;
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-actions {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
  border-top: 1px solid var(--color-neutral-surface-variant);
  padding-top: var(--spacing-md);
}

.btn-primary-action {
  width: 100%;
  padding: 10px 16px;
  background-color: var(--color-primary);
  color: var(--color-neutral-surface);
  border: none;
  border-radius: var(--rounded-md);
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-primary-action:hover {
  background-color: var(--color-primary-dark);
}

.quick-links {
  display: flex;
  gap: var(--spacing-xs);
}

.quick-btn {
  flex: 1;
  padding: 6px 10px;
  background-color: var(--color-neutral-bg);
  border: 1px solid var(--color-divider);
  border-radius: var(--rounded-md);
  color: var(--color-text-primary);
  font-size: 12px;
  font-weight: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.quick-btn:hover {
  background-color: var(--color-neutral-surface-variant);
  border-color: var(--color-primary-light);
  color: var(--color-primary);
}
</style>
