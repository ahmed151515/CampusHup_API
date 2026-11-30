# Tasks: Phase 3 — Admin: Assignments, Faculty Mapping

**Input**: Design documents from `/specs/004-admin-assignments-faculty/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- All descriptions must include exact file paths.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Route stubbing and store initialization.

- [x] T001 Register route placeholders for Phase 3 in `frontend/src/router/index.ts` using `StubComponent.vue` to prevent route gaps.
- [x] T002 Create a skeleton Pinia store for assignment features in `frontend/src/stores/assignmentStore.ts`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core state scaffolding.

- [x] T003 Extend `frontend/src/stores/assignmentStore.ts` with basic state properties, actions, and wrapper methods for calling the Orval-generated Vue Query API hooks.

**Checkpoint**: Foundation ready - User Story 1 implementation can now begin.

---

## Phase 3: User Story 1 - Manage Course-Faculty Assignments (Priority: P1) 🎯 MVP

**Goal**: Assign faculty members to courses one-by-one and manage current assignments (soft deactivation).

**Independent Test**: Manually assign a faculty member to a course, view them in the list, and soft-delete/deactivate them. Verify using `quickstart.md#scenario-1`.

### Implementation for User Story 1

- [x] T004 [P] [US1] Implement the `CourseFacultyTable.vue` component in `frontend/src/components/admin/CourseFacultyTable.vue` to display assigned faculty and handle deactivation actions.
- [x] T005 [US1] Implement the `CourseFacultyAssignments.vue` page in `frontend/src/pages/CourseFacultyAssignments.vue` with search/select faculty dialog and list integration.
- [x] T006 [US1] Update `frontend/src/router/index.ts` to replace the Course-Faculty Assignment stub route with `CourseFacultyAssignments.vue`.

**Checkpoint**: User Story 1 is fully functional and testable independently.

---

## Phase 4: User Story 2 - Manage Course Assignments (Priority: P2)

**Goal**: Complete CRUD operations for assignments on any course.

**Independent Test**: Verify assignments can be created, updated, and deleted for a course. Verify using `quickstart.md#scenario-2`.

### Implementation for User Story 2

- [x] T007 [P] [US2] Extend the Pinia store in `frontend/src/stores/assignmentStore.ts` to support CRUD state actions for course assignments.
- [x] T008 [US2] Implement the `ManageAssignments.vue` page in `frontend/src/pages/ManageAssignments.vue` with the list view and modals for Create/Edit/Delete assignment.
- [x] T009 [US2] Update `frontend/src/router/index.ts` to replace the Course Assignments stub route with `ManageAssignments.vue`.

**Checkpoint**: User Stories 1 and 2 are functional and testable.

---

## Phase 5: User Story 3 - Oversee Assignment Submissions (Read-Only) (Priority: P3)

**Goal**: View a read-only list of student submissions for any assignment.

**Independent Test**: Navigate to the submissions view for an assignment and verify all records display without any grading or edit actions. Verify using `quickstart.md#scenario-3`.

### Implementation for User Story 3

- [x] T010 [P] [US3] Implement the `AssignmentSubmissionTable.vue` component in `frontend/src/components/admin/AssignmentSubmissionTable.vue` to display a read-only list of student submissions.
- [x] T011 [US3] Implement the `AssignmentSubmissions.vue` page in `frontend/src/pages/AssignmentSubmissions.vue` displaying submission details.
- [x] T012 [US3] Update `frontend/src/router/index.ts` to replace the Assignment Submissions stub route with `AssignmentSubmissions.vue`.

**Checkpoint**: All user stories are independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: UX improvements, role verification, and cleanup.

- [x] T013 Verify route role guards and token decoding for Admin-only access across all three new paths in `frontend/src/router/index.ts`.
- [x] T014 Run complete validation scenarios outlined in `specs/004-admin-assignments-faculty/quickstart.md`.
- [x] T015 [P] Run code formatter and linter in `frontend/` directory to ensure clean code standards.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately.
- **Foundational (Phase 2)**: Depends on Setup completion - blocks all user stories.
- **User Stories (Phase 3+)**: All depend on Foundational completion.
  - User Story 1 (P1) is the MVP and should be completed first.
  - User Story 2 and 3 can technically be built in parallel once Phase 2 is complete, but are ordered by priority.
- **Polish (Phase 6)**: Depends on all user stories being complete.

### Within Each User Story

- Pinia store extensions before page components.
- Components before page layouts.
- Routing wiring as the final integration task.

---

## Parallel Opportunities

- T004 (CourseFacultyTable component) and T007 (store CRUD actions) can be worked on in parallel.
- T010 (AssignmentSubmissionTable component) can be worked on in parallel with User Story 2 page views.
- T015 (linting) can be run concurrently with manual testing.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Setup and Foundational phases.
2. Implement User Story 1 (Manage Course-Faculty Assignments).
3. Validate and demo User Story 1.

### Incremental Delivery

1. Verify foundation + US1 (Faculty Assignment MVP).
2. Add US2 (Assignment CRUD).
3. Add US3 (Read-only Submission Oversight).
4. Run cross-cutting verification (role guards & final integration).

---

## Phase 7: Convergence

**Purpose**: Address gaps identified during convergence checks.

- [x] T016 [US3] Implement client-side status filtering (All, Pending, Graded, Late) for the submissions list in `frontend/src/pages/AssignmentSubmissions.vue`.
- [x] T017 [US3] Configure client-side pagination in `frontend/src/components/admin/AssignmentSubmissionTable.vue` to default to 25 items per page.
