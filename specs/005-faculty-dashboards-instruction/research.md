# Research & Architecture Decisions: Faculty Dashboards & Instruction

## Overview

This document resolves all technical decisions, architecture designs, and integration patterns for Feature 005 (Phase 4 — Faculty: Dashboards & Instruction). All decisions strictly align with the project constitution and `DESIGN.md`.

---

## 1. Faculty Assigned Courses Querying & Role Scoping

### Decision
Rely on `GET /api/v1/courses/` (`useApiV1CoursesList`) and `GET /api/v1/accounts/me/` (`useApiV1MeRetrieve`). The backend `CourseViewSet.get_queryset()` already restricts `Course.objects` to `qs.filter(faculty_assignments__faculty=user.faculty_profile)` when the authenticated user's role is `faculty`.

### Rationale
- Zero custom endpoint logic is needed; backend natively delivers the faculty member's assigned courses.
- Course list response provides `course_code`, `course_name`, `credit_hours`, `department`, `description`, `created_by`, and `prerequisites`.
- Authenticated profile details (name, email, department) are fetched via `/accounts/me/`.

### Alternatives Considered
- *Custom endpoint `/faculty/my-courses/`*: Rejected because `GET /courses/` is already role-scoped and adheres to REST conventions.
- *Client-side filtering*: Rejected because backend queryset filtering provides secure server-side isolation.

---

## 2. Faculty Course Dashboard (_v2) Information Architecture

### Decision
Implement `FacultyCourseDashboard.vue` at route `/faculty/courses/:courseCode` matching the Stitch `_v2` design guidelines and repo-root `DESIGN.md` design system. The page contains:
1. **Course Hero Banner**: Displays course title, code, department, credit hours, and description.
2. **Key Metric Cards**: Quick-glance counters for Course Materials, Quizzes, Assignments, and Enrolled Students.
3. **Instructional Navigation Cards**:
   - **Manage Materials**: Direct link to `/faculty/courses/:courseCode/materials` with PDF count.
   - **Manage Quizzes**: Direct link to `/faculty/courses/:courseCode/quizzes` with active quiz stats.
   - **Manage Assignments**: Direct link to `/admin/courses/:courseCode/assignments` or `/faculty/courses/:courseCode/assignments`.
   - **Attendance Sessions**: Shortcut to attendance session management (with unwired badge if endpoint is pending).
   - **Student Roster**: Shortcut with indicator.

### Rationale
- Directly implements User Story 2 and respects Constitution Rule XI (dropping legacy `course_dashboard_faculty` in favor of `_v2`).
- Aggregates queries using Orval hooks (`useApiV1CoursesRetrieve`, `useApiV1ContentsList`, `useApiV1QuizList`, `useApiV1AssignmentsList`) with automatic caching.

### Alternatives Considered
- *Tab-only navigation without dashboard landing*: Rejected because faculty need high-level overview metrics and quick shortcuts when entering an active course context.

---

## 3. Course Materials Management & PDF Upload

### Decision
Implement `ManageCourseMaterials.vue` (`/faculty/courses/:courseCode/materials`) using `useApiV1ContentsList`, `useApiV1ContentsCreate`, `useApiV1ContentsUpdate`, and `useApiV1ContentsDestroy`.
- **Upload Restrictions**: Strict client-side validation enforcing file extension `.pdf`, MIME type `application/pdf`, and maximum file size 50 MB (52,428,800 bytes).
- **Multipart Form Data**: Utilize Orval's generated `FormData` handling in `apiV1ContentsCreate`.
- **AI Indexing Status**: Render clear badge indicating `pending` (yellow), `indexing` (blue pulse), `completed` (green), or `failed` (red).
- **Deletion Safety**: Block delete action with inline warning if material is currently `indexing`.

### Rationale
- Backend `MaterialSerializer` strictly enforces `.pdf` and <= 50MB using `python-magic`. Client-side validation matches backend rules to give immediate feedback.
- AI indexing status provides transparent feedback to faculty on document processing state.

### Alternatives Considered
- *Allowing non-PDF formats on frontend*: Rejected because backend `MaterialViewSet` rejects any non-PDF file with HTTP 400.

---

## 4. Quizzes Management & Nested Question Builder

### Decision
Implement two coordinated interfaces:
1. `ManageQuizzes.vue` (`/faculty/courses/:courseCode/quizzes`):
   - Lists quizzes with `title`, `description`, `duration_minutes`, `question_count`.
   - Actions: "Create Quiz", "Edit Quiz & Questions", "Delete Quiz".
2. `EditQuizQuestions.vue` (`/faculty/courses/:courseCode/quizzes/create` and `/faculty/courses/:courseCode/quizzes/:quizId/edit`):
   - Full unified editor for quiz metadata and question builder.
   - Supports Multiple Choice (`mcq`) questions with 4 choices and `correct_choice` (1, 2, 3, or 4).
   - Supports Essay (`essay`) questions.
   - Dynamic total marks computation (`sum(marks)` across all questions).
   - Up/Down order reordering to maintain sequential `order` values (0, 1, 2, ...).
   - Submits payload matching `QuizCreateUpdate` with nested `questions: QuestionWrite[]`.

### Rationale
- Backend `QuizCreateUpdateSerializer` expects all questions in a single atomic payload when creating or updating a quiz (`instance.questions.all().delete()` and re-inserting).
- Having a dedicated question editor supporting both creation and full editing prevents fragmented state and ensures atomic database updates.

### Alternatives Considered
- *Separate question CRUD endpoints*: Backend does not expose individual question endpoints; it uses nested question writes on `QuizViewSet` (`create` / `update`).

---

## 5. Handling Quiz Submission Lock & Deletion Rules

### Decision
When editing or deleting a quiz, handle HTTP 400 validation errors gracefully. If backend returns `{"detail": "Cannot edit a quiz that already has student submissions."}` or `{"detail": "Cannot delete a quiz that already has student submissions."}`, display a prominent, user-friendly alert explaining that the quiz is locked due to existing student submissions. In edit mode, if submissions exist, disable form inputs and display a read-only lock banner.

### Rationale
- Matches backend enforcement in `QuizViewSet.perform_update` and `QuizViewSet.perform_destroy`.
- Protects academic integrity by informing faculty clearly why changes cannot be applied.

---

## 6. Routing & Role Determination

### Decision
Update `frontend/src/router/index.ts` to register the new faculty routes:
- `/faculty/dashboard` -> `FacultyDashboard.vue` (meta: `requiresAuth: true, role: 'faculty'`)
- `/faculty/courses` -> `FacultyCourses.vue` (meta: `requiresAuth: true, role: 'faculty'`)
- `/faculty/courses/:courseCode` -> `FacultyCourseDashboard.vue` (meta: `requiresAuth: true, role: 'faculty'`)
- `/faculty/courses/:courseCode/materials` -> `ManageCourseMaterials.vue` (meta: `requiresAuth: true, role: 'faculty'`)
- `/faculty/courses/:courseCode/quizzes` -> `ManageQuizzes.vue` (meta: `requiresAuth: true, role: 'faculty'`)
- `/faculty/courses/:courseCode/quizzes/create` -> `EditQuizQuestions.vue` (meta: `requiresAuth: true, role: 'faculty'`)
- `/faculty/courses/:courseCode/quizzes/:quizId/edit` -> `EditQuizQuestions.vue` (meta: `requiresAuth: true, role: 'faculty'`)

Update `router.beforeEach` to redirect authenticated faculty from `/` to `/faculty/dashboard`.

### Rationale
- Satisfies Constitution Rule III (No Forward Gaps) and Rule IV (Role Determination from JWT only).
