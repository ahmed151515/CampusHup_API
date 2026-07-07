import { createBrowserRouter, Navigate } from 'react-router-dom';
import { ProtectedRoute } from './ProtectedRoute';
import { AdminRoute } from './AdminRoute';
import { AppLayout } from '@/app/layout/AppLayout';

// Auth pages
import { LoginPage } from '@/features/auth/LoginPage';
import { PasswordResetRequestPage } from '@/features/auth/PasswordResetRequestPage';
import { PasswordResetConfirmPage } from '@/features/auth/PasswordResetConfirmPage';

// Chat pages
import { ChatGroupsPage } from '@/features/chat/ChatGroupsPage';
import { ChatConversationPage } from '@/features/chat/ChatConversationPage';

// Profile
import { ProfilePage } from '@/features/profile/ProfilePage';

// System / error pages
import { UnauthorizedPage } from '@/features/system-pages/UnauthorizedPage';
import { NotFoundPage } from '@/features/system-pages/NotFoundPage';
import { ServerErrorPage } from '@/features/system-pages/ServerErrorPage';

// Admin modules
import { AdminDashboard } from '@/features/admin/dashboard/AdminDashboard';
import { DepartmentsPage } from '@/features/admin/departments/DepartmentsPage';
import { DepartmentDetailsPage } from '@/features/admin/departments/DepartmentDetailsPage';
import { FacultyPage } from '@/features/admin/faculty/FacultyPage';
import { FacultyDetailsPage } from '@/features/admin/faculty/FacultyDetailsPage';
import { StudentsPage } from '@/features/admin/students/StudentsPage';
import { StudentDetailsPage } from '@/features/admin/students/StudentDetailsPage';
import { CoursesPage } from '@/features/admin/courses/CoursesPage';
import { CourseDetailsPage } from '@/features/admin/courses/CourseDetailsPage';
import { CourseFacultyPage } from '@/features/admin/course-faculty/CourseFacultyPage';
import { CurriculumListPage } from '@/features/admin/curriculum/CurriculumListPage';
import { CurriculumBoard } from '@/features/admin/curriculum/CurriculumBoard';

export const router = createBrowserRouter([
  // Public routes
  { path: '/login', element: <LoginPage /> },
  { path: '/password-reset', element: <PasswordResetRequestPage /> },
  { path: '/password-reset/confirm', element: <PasswordResetConfirmPage /> },

  // Shared system/error routes (accessible without auth so the interceptor can navigate here)
  { path: '/403', element: <UnauthorizedPage /> },
  { path: '/404', element: <NotFoundPage /> },
  { path: '/500', element: <ServerErrorPage /> },

  // Protected routes: ProtectedRoute guards auth, AppLayout adds the nav bar
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <AppLayout />,
        children: [
          { path: '/', element: <Navigate to="/chat" replace /> },
          { path: '/chat', element: <ChatGroupsPage /> },
          { path: '/chat/:courseCode', element: <ChatConversationPage /> },
          { path: '/profile', element: <ProfilePage /> },
        ],
      },
    ],
  },
  
  // Admin routes: AdminRoute guards auth + role, AppLayout adds the nav bar
  {
    path: '/admin',
    element: <AdminRoute />,
    children: [
      {
        element: <AppLayout />,
        children: [
          { path: '', element: <AdminDashboard /> },
          { path: 'departments', element: <DepartmentsPage /> },
          { path: 'departments/:code', element: <DepartmentDetailsPage /> },
          { path: 'faculty', element: <FacultyPage /> },
          { path: 'faculty/:code', element: <FacultyDetailsPage /> },
          { path: 'students', element: <StudentsPage /> },
          { path: 'students/:code', element: <StudentDetailsPage /> },
          { path: 'courses', element: <CoursesPage /> },
          { path: 'courses/:code', element: <CourseDetailsPage /> },
          { path: 'course-faculty', element: <CourseFacultyPage /> },
          { path: 'curriculum', element: <CurriculumListPage /> },
          { path: 'curriculum/:id', element: <CurriculumBoard /> },
        ],
      },
    ],
  },

  // Catch-all 404
  { path: '*', element: <NotFoundPage /> },
]);
