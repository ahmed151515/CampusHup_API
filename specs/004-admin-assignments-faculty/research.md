# Research: Phase 3 — Admin: Assignments, Faculty Mapping

**Date**: 2026-07-10 | **Feature**: `specs/004-admin-assignments-faculty`

## Resolved Technical Decisions

### 1. Faculty-to-Course Assignment API

- **Decision**: Use `CourseFacultyViewSet` at `/courses/{course_course_code}/faculty/`
- **Rationale**: Direct match for the spec requirement. Deactivation uses `PATCH .../deactivate/` endpoint (not DELETE), satisfying the constitution's soft-delete rule for models with an `active` attribute.
- **Alternatives considered**: Hard-deleting via `DELETE .../faculty/{id}/` — rejected because the CourseFaculty model has an active attribute per the deactivate endpoint's existence.
- **Key endpoints**:
  - `GET /courses/{course_course_code}/faculty/` — list assignments
  - `POST /courses/{course_course_code}/faculty/` — create assignment
  - `PATCH /courses/{course_course_code}/faculty/{id}/deactivate/` — soft-deactivate
  - `PUT/PATCH /courses/{course_course_code}/faculty/{id}/` — update assignment details

### 2. Assignment CRUD API

- **Decision**: Use `AssignmentViewSet` at `/{course_code}/assignments/`
- **Rationale**: Full CRUD is available (GET, POST, PUT, PATCH, DELETE). The backend provides hard-delete via DELETE. There is no `is_active` attribute surfaced on assignments in the index, so standard DELETE is appropriate.
- **Alternatives considered**: Soft-delete pattern — not applicable here since the endpoint exposes DELETE with no `/deactivate/` sub-action.
- **Key endpoints**:
  - `GET /{course_code}/assignments/` — list
  - `POST /{course_code}/assignments/` — create
  - `PUT/PATCH /{course_code}/assignments/{id}/` — update
  - `DELETE /{course_code}/assignments/{id}/` — delete

### 3. Assignment Submissions API (Read-Only for Admin)

- **Decision**: Use `SubmissionViewSet` at `/{course_code}/assignments/{assignment_pk}/submissions/` in **read-only mode** — only GET endpoints are consumed; grade-write endpoint (`PATCH .../grade/`) is intentionally never called by Admin UI.
- **Rationale**: Clarification confirmed Admin has read-only access to submissions. The endpoint exists but the frontend will not render any grade-edit controls for the Admin role, enforcing the permission boundary at the UI layer.
- **Alternatives considered**: Backend-level permission restriction — deferred to backend team if needed; frontend enforces it via UI.

### 4. Route Structure

- **Decision**: Use nested routes under `/admin/courses/:courseCode/` for assignments and faculty.
  - `/admin/courses/:courseCode/faculty` → CourseFacultyAssignments.vue
  - `/admin/courses/:courseCode/assignments` → ManageAssignments.vue
  - `/admin/courses/:courseCode/assignments/:assignmentId/submissions` → AssignmentSubmissions.vue
- **Rationale**: Nesting under course code is required because all three APIs are course-scoped. It provides clear URL hierarchy and matches the backend's resource nesting.
- **Alternatives considered**: Separate flat routes like `/admin/faculty-assignments` — rejected as it loses the course context needed for API calls.

### 5. State Management

- **Decision**: Introduce a new `assignmentStore.ts` in `frontend/src/stores/` to manage assignment and course-faculty state. Submissions are fetched on-demand (not cached) since they are read-only and page-specific.
- **Rationale**: Consistent with Phase 2 pattern (dedicated store per entity group). Submissions don't need a store since they are read-only and tied to a specific assignment view.
- **Alternatives considered**: Reusing the Phase 2 entity store — rejected to avoid coupling and keep stores focused.

### 6. Orval-Generated Hooks

- **Decision**: All API calls go through Orval-generated Vue Query hooks in `frontend/src/api/`. Manual Axios calls are prohibited per constitution rule XV.
- **Rationale**: Ensures type safety, caching, and loading/error state management are handled consistently with the rest of the app.
- **Alternatives considered**: Direct Axios calls — rejected per constitution.
