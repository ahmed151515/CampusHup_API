# CampusHub Web Frontend

> **Status: Work in Progress (Not Finished Yet)**
> The web frontend is currently under active development. Authentication, Admin management workflows, and core Faculty workflows are implemented, while Student-facing views and several secondary routes are still stubbed (`StubComponent.vue`) or pending implementation.

The `frontend/` directory contains the **Vue 3 + TypeScript** single-page application for CampusHub, connected to the Django REST API via Orval-generated TanStack Vue Query hooks.

---

## Tech Stack

- **Framework:** Vue 3 (`<script setup>` SFCs) + TypeScript + Vite
- **Routing & State:** `vue-router` (JWT role-based route guards), `pinia`
- **Data Fetching & API Client:** `@tanstack/vue-query`, `axios`, and `orval` (auto-generated typed hooks and models in `src/api/` from the OpenAPI schema)
- **Auth:** `jwt-decode` (role claims read directly from the JWT access token)

---

## Current Implementation Status

### Implemented
- **Authentication:** `Login`, `ResetPassword`, `ResetPasswordConfirm`, and role-based error pages (`Unauthorized`, `NotFound`, `ServerError`)
- **Admin Portal (`/admin/*`):**
  - `AdminDashboard`
  - `ManageDepartments`, `ManageFaculty`, `ManageStudents`
  - `ManageCourses`, `CourseFacultyAssignments`, `CurriculumPlanner`
  - `ManageAssignments`, `AssignmentSubmissions`
- **Faculty Portal (`/faculty/*`):**
  - `FacultyDashboard`, `FacultyCourses`, `FacultyCourseDashboard`
  - `ManageCourseMaterials`
  - `ManageQuizzes`, `EditQuizQuestions` (create & edit quiz questions)

### Pending / Stubbed (Not Yet Finished)
- **Root Dashboard Redirect (`/`):** Currently points to `StubComponent.vue`
- **Faculty Assignments (`/faculty/assignments`):** Currently points to `StubComponent.vue`
- **Student Portal (`/student/*`):** `StudentCourses` and `StudentAssignments` currently point to `StubComponent.vue`; remaining student workflows (quizzes, attendance check-in, course chat, AI advisor) are not yet built on the web client

---

## Local Development

```bash
cd frontend

# Install dependencies
pnpm install   # or npm install

# Start Vite dev server
pnpm dev       # or npm run dev

# Type-check and build for production
pnpm build     # or npm run build

# Regenerate API hooks from OpenAPI schema
pnpm api:generate
```

See the repository root [README.md](../README.md) for full system architecture and backend setup.
