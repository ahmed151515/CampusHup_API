# Tasks: Phase 2 — Admin

**Input**: Design documents from `/specs/002-admin/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are omitted as they were not explicitly requested in the specification or plan.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Critical Note to Implementing LLM**: Ensure you read the following skills before or during implementation:
- `/vercel-react-best-practices`
- `/frontend-design`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/src/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure for the admin module.

- [x] T001 Create admin module folder structure in `frontend/src/features/admin/`
- [x] T002 Update `frontend/src/app/router/index.tsx` to add an `AdminRoute` guard checking the `admin` role claim.
- [x] T003 Set up the base admin routing tree under `/admin` in the router.
- [x] T004 Review `/vercel-react-best-practices` and `/frontend-design` to align implementation standards.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented.

- [x] T005 Create shared generic API service hooks for CRUD operations using `apiClient` in `frontend/src/lib/` or `frontend/src/features/admin/api/`
- [x] T006 Implement the shared `ManagementPage` shell component (list view + table) in `frontend/src/components/management/ManagementPage.tsx`
- [x] T007 Implement the shared form modal component for add/edit actions in `frontend/src/components/management/ManagementFormModal.tsx`
- [x] T008 Implement the shared delete confirmation dialog in `frontend/src/components/management/ConfirmDeleteDialog.tsx`
- [x] T009 Ensure shared components adhere to `DESIGN.md` tokens and logical CSS properties (RTL support).

**Checkpoint**: Foundation ready - user story implementation can now begin.

---

## Phase 3: User Story 1 - Navigate Administrative Modules From the Dashboard (Priority: P1) 🎯 MVP

**Goal**: Admins see a dashboard with entry points to all administrative modules.

**Independent Test**: Sign in as admin, reach the dashboard, verify module cards render (Departments, Faculty, Students, Courses, Curriculum), and verify clicking them navigates to the expected placeholder routes.

### Implementation for User Story 1

- [x] T010 [US1] Create the admin dashboard component in `frontend/src/features/admin/dashboard/AdminDashboard.tsx`
- [x] [P] T011 [US1] Implement a hardcoded list of module cards (Departments, Faculty, Students, Courses, Curriculum) with a visible notice explaining it is a static stopgap per research findings.
- [x] [P] T012 [US1] Style the dashboard using `DESIGN.md` specifications, ensuring a premium, vibrant feel.
- [x] [P] T013 [US1] Wire the dashboard module cards to navigate to their respective sub-routes within the `/admin` path.

**Checkpoint**: Dashboard is functional and navigable.

---

## Phase 4: User Story 2 - Manage Academic Records Via CRUD Management Pages (Priority: P1)

**Goal**: Admins can create, browse, edit, and delete records for Departments, Faculty members, Students, Courses, and Course-Faculty Assignments.

**Independent Test**: Navigate to any of the 5 management pages, verify data lists correctly, add a new record, edit it, and delete it with confirmation.

### Implementation for User Story 2

- [x] T014 [US2] Implement Department management page leveraging `ManagementPage` in `frontend/src/features/admin/departments/DepartmentsPage.tsx`
- [x] [P] T015 [US2] Define Department form schema (Zod) and wire Add/Edit/Delete API calls.
- [x] [P] T016 [US2] Implement Faculty management page in `frontend/src/features/admin/faculty/FacultyPage.tsx`
- [x] [P] T017 [US2] Define Faculty form schema and wire API calls.
- [x] [P] T018 [US2] Implement Student management page in `frontend/src/features/admin/students/StudentsPage.tsx`
- [x] [P] T019 [US2] Define Student form schema and wire API calls (include nested `student_profile.join_date_year`).
- [x] [P] T020 [US2] Implement Course management page in `frontend/src/features/admin/courses/CoursesPage.tsx`
- [x] [P] T021 [US2] Define Course form schema and wire API calls.
- [x] [P] T022 [US2] Implement Course-Faculty Assignment management page in `frontend/src/features/admin/course-faculty/CourseFacultyPage.tsx`
- [x] [P] T023 [US2] Define Course-Faculty form schema and wire API calls.
- [x] T024 [US2] Ensure all lists surface backend validation/rejection errors gracefully in the UI.

**Checkpoint**: All basic CRUD operations work for the 5 core administrative modules.

---

## Phase 5: User Story 3 - Review and Manage Resource-Specific Details (Priority: P2)

**Goal**: Admins can open detailed views for resources and perform specific actions (e.g. course prerequisites, student GPA refresh, faculty assignment history).

**Independent Test**: Open the details page for a department, course, student, and faculty member. Verify the additional fields and specific actions function correctly by interacting with them.

### Implementation for User Story 3

- [x] T025 [US3] Implement Department details page showing fields and the associated courses list (`GET /api/v1/accounts/departments/{code}/courses/`) in `frontend/src/features/admin/departments/DepartmentDetailsPage.tsx`
- [x] [P] T026 [US3] Implement Course details page supporting prerequisite addition (`POST .../add-prerequisite/`) and removal (`POST .../remove-prerequisite/`) in `frontend/src/features/admin/courses/CourseDetailsPage.tsx`
- [x] [P] T027 [US3] Implement Student details page supporting curriculum assignment (`POST .../assign-curriculum/`) and GPA refresh (`POST .../refresh-gpa/`) in `frontend/src/features/admin/students/StudentDetailsPage.tsx`
- [x] [P] T028 [US3] Implement Faculty details page showing assignment history (`GET /api/v1/courses/{course_code}/faculty/`) and deactivation (`PATCH .../deactivate/`) in `frontend/src/features/admin/faculty/FacultyDetailsPage.tsx`
- [x] T029 [US3] Wire all management pages to navigate to their respective details pages upon selecting a record.

**Checkpoint**: Resource-specific actions and detailed views are fully functional.

---

## Phase 6: User Story 4 - Manage Curriculum Structure Using a Board Layout (Priority: P2)

**Goal**: Admins can view and edit a curriculum in a multi-column board, dragging and dropping course slots.

**Independent Test**: Navigate to a curriculum board, add a slot, drag it to another level, and drag it to the trash zone.

### Implementation for User Story 4

- [x] T030 [US4] Implement Curriculum management list page (to select/create a curriculum) in `frontend/src/features/admin/curriculum/CurriculumListPage.tsx`
- [x] T031 [US4] Implement the base Curriculum Board layout component using `@dnd-kit` in `frontend/src/features/admin/curriculum/CurriculumBoardPage.tsx`
- [x] T032 [US4] Wire the board to fetch curriculum levels and slots, rendering one column per level (`level_number` ordered).
- [x] T033 [US4] Implement "Add Slot" action and form modal per level column.
- [x] T034 [US4] Implement drag-and-drop movement of slots between levels, executing the `PATCH` on drop completion.
- [x] T035 [US4] Implement visual-only reordering of slots within a level, displaying a clear notice that this order is not saved.
- [x] T036 [US4] Implement the trash drop zone during dragging, with a confirmation dialog triggering slot deletion.
- [x] T037 [US4] Implement the eligible-course manager for elective slots during the slot edit flow (using `POST`/`DELETE` on `.../eligible-courses/`).

**Checkpoint**: Curriculum drag-and-drop management is fully functional and responsive.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validations and UX improvements.

- [x] T038 Review all forms and pages for strict adherence to `DESIGN.md` and `/frontend-design` aesthetics.
- [x] T039 Run the quickstart validation scenarios defined in `specs/002-admin/quickstart.md`
- [x] T040 Review performance optimizations based on `/vercel-react-best-practices`.

---

## Dependencies & Execution Order

- **Phase 1 (Setup)** & **Phase 2 (Foundational)** block all subsequent phases.
- **Phase 3 (Dashboard)** provides the entry points for the rest of the app.
- **Phase 4 (CRUD Management)** blocks **Phase 5 (Details Pages)**, as the details pages are navigated to from the lists.
- **Phase 6 (Curriculum Board)** can be developed in parallel with Phase 4 or 5 once foundational components are ready.

---

## Phase 8: Convergence

**Purpose**: Close remaining gaps between implementation and the feature specification.

- [x] T041 Wire board to fetch real curriculum levels and slots instead of using hardcoded mock data per FR-015, FR-016 (missing)
- [x] T042 Implement "Add Slot" action per level per FR-017 (missing)
- [x] T043 Implement backend persistence for cross-level slot moves per FR-019 (missing)
- [x] T044 Add trash drop zone and delete confirmation per FR-020 (missing)
- [x] T045 Implement eligible-course manager per FR-022 (missing)
