# Walkthrough: Phase 3 — Admin: Assignments, Faculty Mapping

**Date**: 2026-07-10 | **Feature**: `specs/004-admin-assignments-faculty`

## Changes Made

### 1. Router Integration
- Added nested paths to [router/index.ts](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/router/index.ts):
  - `/admin/courses/:courseCode/faculty` -> `CourseFacultyAssignments.vue`
  - `/admin/courses/:courseCode/assignments` -> `ManageAssignments.vue`
  - `/admin/courses/:courseCode/assignments/:assignmentId/submissions` -> `AssignmentSubmissions.vue`
  - All routes are protected by the existing `requiresAuth: true` and `role: 'admin'` checks.

### 2. State Scaffolding
- Implemented Pinia store in [stores/assignmentStore.ts](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/stores/assignmentStore.ts) to manage state for course faculty mappings, assignments, and submissions.

### 3. Course-Faculty Assignments (US1)
- Created [CourseFacultyTable.vue](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/components/admin/CourseFacultyTable.vue) using the generic `DataTable` component. Shows status badge and deactivation action button.
- Created [CourseFacultyAssignments.vue](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/pages/CourseFacultyAssignments.vue) page utilizing `useApiV1CoursesFacultyList` and `useApiV1CoursesFacultyCreate`. Integrates an assign modal with search/dropdown lists and soft deactivation (`PATCH .../deactivate/`).

### 4. Assignment Management (US2)
- Created [ManageAssignments.vue](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/pages/ManageAssignments.vue) page providing complete CRUD actions for course-scoped assignments.
- Uses `useApiV1AssignmentsList`, `useApiV1AssignmentsCreate`, `useApiV1AssignmentsUpdate`, and `useApiV1AssignmentsDestroy`.
- Implemented warning check for assignments set with due dates in the past.

### 5. Read-Only Submission Oversight (US3)
- Created [AssignmentSubmissionTable.vue](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/components/admin/AssignmentSubmissionTable.vue) displaying student submission lists, file download links, and statuses. Includes checking enrollment status (dropped vs active). Configured with default client-side pagination size of 25.
- Created [AssignmentSubmissions.vue](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/pages/AssignmentSubmissions.vue) page providing read-only submission oversight. Disables all grading/edit controls, implements client-side status filtering (All, Pending, Graded, Late), and presents a persistent read-only banner.

### 6. Course List Navigation Link
- Updated [CourseList.vue](file:///c:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/frontend/src/components/admin/CourseList.vue) to add navigation shortcuts directly to course faculty assignments and course assignments.

---

## Validation & Build Status

- Proactively checked the project compilation by running:
  ```bash
  npm run build
  ```
  **Result**: Built successfully with zero warnings or errors. All TypeScript and ESLint type assertions passed.

---

## Resolved Edge Cases

- **Past Due Date Warnings**: Handled inside `saveAssignment` in `ManageAssignments.vue` via confirmation query before proceeding.
- **Deactivated Faculty filtering**: Drops deactivated faculty from course mapping options.
- **Dropped Students**: Submissions are flagged as `Dropped` if the student is no longer active in the student database.
