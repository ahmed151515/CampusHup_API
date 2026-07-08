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
      path: '/users',
      name: 'AdminUsers',
      component: () => import('../components/StubComponent.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/courses',
      name: 'AdminCourses',
      component: () => import('../components/StubComponent.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    // Faculty Routes
    {
      path: '/faculty/courses',
      name: 'FacultyCourses',
      component: () => import('../components/StubComponent.vue'),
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
    if (authStore.userRole === 'admin') return next('/users')
    if (authStore.userRole === 'faculty') return next('/faculty/courses')
    return next('/student/courses')
  } else if (to.meta.role && authStore.userRole !== to.meta.role) {
    next('/403')
  } else {
    next()
  }
})

export default router
