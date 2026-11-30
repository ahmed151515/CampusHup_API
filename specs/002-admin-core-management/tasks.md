---
description: "Actionable, dependency-ordered tasks for Phase 2: Admin Core Management"
---

# Tasks: Admin Core Management

**Input**: Design documents from `/specs/002-admin-core-management/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Organization**: Tasks are grouped by user story. Per user request, tasks are highly granular and each story begins with an explicit verification/discovery task to prevent hallucination.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify the existing Phase 1 skeleton and setup shared stores.

- [x] T001 Verify Phase 1 routing skeleton in `frontend/src/router/index.js` (or equivalent)
- [x] T002 Inspect `frontend/src/api/` or `frontend/vite.config.ts` to ensure the proxy to the backend is configured correctly.
- [x] T003 Create the base Admin layout wrapper component if it doesn't already exist in `frontend/src/layouts/AdminLayout.vue`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Base utilities that ALL user stories need.

- [x] T004 Create a generic API client utility (e.g., using fetch/axios) in `frontend/src/utils/api.js` (if missing from Phase 1) to handle JWT tokens automatically.
- [x] T005 [P] Create a generic Modal component `frontend/src/components/common/Modal.vue` for CRUD forms.
- [x] T006 [P] Create a generic Table component `frontend/src/components/common/DataTable.vue` with client-side pagination support.

**Checkpoint**: Foundation ready - UI primitives are ready for user stories.

---

## Phase 3: User Story 1 - Admin Dashboard (Priority: P1) 🎯 MVP

**Goal**: Build the high-level metrics dashboard.

**Independent Test**: Load the dashboard page and verify mock/actual summary statistics load.

### Implementation for User Story 1

- [x] T007 [US1] Inspect `backend_endpoints_index.md` for any dashboard/summary endpoints (if none exist, we will calculate metrics exclusively from the base lists without using any mock data).
- [x] T008 [US1] Create the Admin Pinia store in `frontend/src/stores/adminStore.js` to manage dashboard state.
- [x] T009 [US1] Create the `DashboardMetrics.vue` component in `frontend/src/components/admin/DashboardMetrics.vue` to display high-level stats.
- [x] T010 [US1] Wire the dashboard component into `frontend/src/pages/AdminDashboard.vue`.

**Checkpoint**: At this point, User Story 1 should be fully functional.

---

## Phase 4: User Story 2 - Manage Departments (Priority: P2)

**Goal**: CRUD for Departments.

**Independent Test**: View departments list, create a department, and attempt to delete it.

### Implementation for User Story 2

- [x] T011 [US2] Read the Department endpoints in `backend_endpoints_index.md` and verify the `backend/accounts/views/department.py` serializer fields.
- [x] T012 [P] [US2] Create the Department API service methods in `frontend/src/services/department.js`.
- [x] T013 [P] [US2] Create the Pinia store `frontend/src/stores/departmentStore.js` mapping to the data model.
- [x] T014 [US2] Create `DepartmentList.vue` in `frontend/src/components/admin/` using the generic `DataTable.vue`.
- [x] T015 [US2] Create `DepartmentModal.vue` in `frontend/src/components/admin/` with the form mapped to `code`, `name`, `description`.
- [x] T016 [US2] Wire the list and modal into `frontend/src/pages/ManageDepartments.vue`.
- [x] T017 [US2] Implement the frontend validation block that prevents deletion if related entities exist, showing an error toast/alert.

---

## Phase 5: User Story 3 - Manage Faculty (Priority: P3)

**Goal**: CRUD for Faculty.

**Independent Test**: View faculty list, soft-delete a faculty member (`is_active=False`).

### Implementation for User Story 3

- [x] T018 [US3] Read the Faculty endpoints in `backend_endpoints_index.md` and check `FacultySerializer` in `backend/accounts/serializers.py` for exact payload nesting.
- [x] T019 [P] [US3] Create the Faculty API service methods in `frontend/src/services/faculty.js`.
- [x] T020 [P] [US3] Create the Pinia store `frontend/src/stores/facultyStore.js`.
- [x] T021 [US3] Create `FacultyList.vue` in `frontend/src/components/admin/`.
- [x] T022 [US3] Create `FacultyModal.vue` in `frontend/src/components/admin/` (Requires fetching the Departments list from `departmentStore` for the dropdown).
- [x] T023 [US3] Wire the list and modal into `frontend/src/pages/ManageFaculty.vue`.
- [x] T024 [US3] Verify the delete button dispatches a `PATCH` with `{"is_active": false}` instead of `DELETE`.

---

## Phase 6: User Story 4 - Manage Students (Priority: P4)

**Goal**: CRUD for Students.

**Independent Test**: View students list, soft-delete a student.

### Implementation for User Story 4

- [x] T025 [US4] Read the Student endpoints in `backend_endpoints_index.md` and check `StudentSerializer` in `backend/accounts/serializers.py` for the nested `student_profile` fields.
- [x] T026 [P] [US4] Create the Student API service methods in `frontend/src/services/student.js`.
- [x] T027 [P] [US4] Create the Pinia store `frontend/src/stores/studentStore.js`.
- [x] T028 [US4] Create `StudentList.vue` in `frontend/src/components/admin/`.
- [x] T029 [US4] Create `StudentModal.vue` in `frontend/src/components/admin/` (Requires Departments dropdown).
- [x] T030 [US4] Wire the list and modal into `frontend/src/pages/ManageStudents.vue`.
- [x] T031 [US4] Verify the delete button dispatches a `PATCH` with `{"is_active": false}`.

---

## Phase 7: User Story 5 - Manage Courses (Priority: P5)

**Goal**: CRUD for Courses.

**Independent Test**: View courses list, soft-delete a course.

### Implementation for User Story 5

- [x] T032 [US5] Read the Course endpoints in `backend_endpoints_index.md` and check `CourseSerializer` in `backend/courses/serializers.py`.
- [x] T033 [P] [US5] Create the Course API service methods in `frontend/src/services/course.js`.
- [x] T034 [P] [US5] Create the Pinia store `frontend/src/stores/courseStore.js`.
- [x] T035 [US5] Create `CourseList.vue` in `frontend/src/components/admin/`.
- [x] T036 [US5] Create `CourseModal.vue` in `frontend/src/components/admin/` (Includes fields for `credit_hours` and multiselect for `prerequisites`).
- [x] T037 [US5] Wire the list and modal into `frontend/src/pages/ManageCourses.vue`.
- [x] T038 [US5] Verify the delete button dispatches a `PATCH` with `{"is_active": false}`.

---

## Phase 8: User Story 6 - Curriculum Board (Priority: P6)

**Goal**: Interactive drag-and-drop or visual board for mapping courses to curriculum slots.

**Independent Test**: Create a curriculum level, add a slot, assign an eligible course.

### Implementation for User Story 6

- [x] T039 [US6] Read the Curriculum, Level, and Slot endpoints in `backend_endpoints_index.md` to map out the nested API interactions.
- [x] T040 [P] [US6] Create the API service methods in `frontend/src/services/curriculum.js`.
- [x] T041 [US6] Create the Pinia store `frontend/src/stores/curriculumStore.js`.
- [x] T042 [US6] Create `CurriculumBoard.vue` in `frontend/src/components/admin/` representing the visual levels and slots.
- [x] T043 [US6] Connect the board components to the `curriculumStore` actions (Add Level, Add Slot, Assign Course).
- [x] T044 [US6] Wire the board into `frontend/src/pages/CurriculumPlanner.vue`.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T045 Check all CRUD lists for empty states and implement if missing in `frontend/src/components/common/DataTable.vue` (e.g., displaying "No records found" with a standardized illustration or text).
- [x] T046 Add success and error toasts using a global notification system in `frontend/src/utils/notifications.js` (or similar component) for API responses.
- [x] T047 Run through `quickstart.md` validation manually to ensure all UI flows map precisely to the backend endpoints.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Can start immediately
- **Foundational (Phase 2)**: Depends on Setup
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion. Story 2 MUST precede 3 and 4 (Department needed for forms). Story 5 MUST precede 6 (Courses needed for Curriculum).

### Implementation Strategy

1. Complete Setup and Foundational tasks.
2. Build User Story 2 (Departments) first because it's a foreign key required by Faculty, Students, and Courses.
3. Build User Stories 3, 4, 5 in any order.
4. Build User Story 6 (Curriculum) last.

---

## Phase 10: Convergence

- [ ] T048 Migrate Manage Courses and related components to use Orval Vue Query hooks instead of `courseStore`. per Constitution XV (contradicts)
- [ ] T049 Migrate Manage Departments and related components to use Orval Vue Query hooks instead of `departmentStore`. per Constitution XV (contradicts)
- [ ] T050 Migrate Manage Faculty and related components to use Orval Vue Query hooks instead of `facultyStore`. per Constitution XV (contradicts)
- [ ] T051 Migrate Manage Students and related components to use Orval Vue Query hooks instead of `studentStore`. per Constitution XV (contradicts)
- [ ] T052 Migrate Curriculum Planner to use Orval Vue Query hooks instead of `curriculumStore`. per Constitution XV (contradicts)
- [ ] T053 Migrate Admin Dashboard to use Orval Vue Query hooks instead of `adminStore`. per Constitution XV (contradicts)
- [ ] T054 Refactor authentication logic to use Orval generated endpoints where applicable (or remove manual Axios instance references) in `auth.ts`. per Constitution XV (contradicts)
