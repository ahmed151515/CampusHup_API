import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('../pages/Login.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/reset-password',
      name: 'ResetPassword',
      component: () => import('../pages/ResetPassword.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/reset-password/confirm',
      name: 'ResetPasswordConfirm',
      component: () => import('../pages/ResetPasswordConfirm.vue'),
      meta: { requiresAuth: false }
    },
    // Dashboard (redirect based on role)
    {
      path: '/',
      name: 'Dashboard',
      component: () => import('../components/StubComponent.vue'),
      meta: { requiresAuth: true }
    },
    // Admin Routes
    {
      path: '/admin/dashboard',
      name: 'AdminDashboard',
      component: () => import('../pages/AdminDashboard.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/departments',
      name: 'AdminDepartments',
      component: () => import('../pages/ManageDepartments.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/faculty',
      name: 'AdminFaculty',
      component: () => import('../pages/ManageFaculty.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/students',
      name: 'AdminStudents',
      component: () => import('../pages/ManageStudents.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/courses',
      name: 'AdminCourses',
      component: () => import('../pages/ManageCourses.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/courses/:courseCode/faculty',
      name: 'AdminCourseFaculty',
      component: () => import('../pages/CourseFacultyAssignments.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/courses/:courseCode/assignments',
      name: 'AdminCourseAssignments',
      component: () => import('../pages/ManageAssignments.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/courses/:courseCode/assignments/:assignmentId/submissions',
      name: 'AdminAssignmentSubmissions',
      component: () => import('../pages/AssignmentSubmissions.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/curriculum',
      name: 'AdminCurriculum',
      component: () => import('../pages/CurriculumPlanner.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    // Faculty Routes
    {
      path: '/faculty/dashboard',
      name: 'FacultyDashboard',
      component: () => import('../pages/FacultyDashboard.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/courses',
      name: 'FacultyCourses',
      component: () => import('../pages/FacultyCourses.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/courses/:courseCode',
      name: 'FacultyCourseDashboard',
      component: () => import('../pages/FacultyCourseDashboard.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/courses/:courseCode/materials',
      name: 'ManageCourseMaterials',
      component: () => import('../pages/ManageCourseMaterials.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/courses/:courseCode/quizzes',
      name: 'ManageQuizzes',
      component: () => import('../pages/ManageQuizzes.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/courses/:courseCode/quizzes/create',
      name: 'CreateQuiz',
      component: () => import('../pages/EditQuizQuestions.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/courses/:courseCode/quizzes/:quizId/edit',
      name: 'EditQuizQuestions',
      component: () => import('../pages/EditQuizQuestions.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    {
      path: '/faculty/assignments',
      name: 'FacultyAssignments',
      component: () => import('../components/StubComponent.vue'),
      meta: { requiresAuth: true, role: 'faculty' }
    },
    // Student Routes
    {
      path: '/student/courses',
      name: 'StudentCourses',
      component: () => import('../components/StubComponent.vue'),
      meta: { requiresAuth: true, role: 'student' }
    },
    {
      path: '/student/assignments',
      name: 'StudentAssignments',
      component: () => import('../components/StubComponent.vue'),
      meta: { requiresAuth: true, role: 'student' }
    },
    // Error routes
    {
      path: '/403',
      name: 'Unauthorized',
      component: () => import('../pages/Unauthorized.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/500',
      name: 'ServerError',
      component: () => import('../pages/ServerError.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('../pages/NotFound.vue'),
      meta: { requiresAuth: false }
    }
  ]
})

// Route Guards
router.beforeEach((to, _from, next) => {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isAuthenticated

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && isAuthenticated) {
    next('/')
  } else if (to.path === '/' && isAuthenticated) {
    if (authStore.userRole === 'admin') return next('/admin/dashboard')
    if (authStore.userRole === 'faculty') return next('/faculty/dashboard')
    return next('/student/courses')
  } else if (to.meta.role && authStore.userRole !== to.meta.role) {
    next('/403')
  } else {
    next()
  }
})

export default router
