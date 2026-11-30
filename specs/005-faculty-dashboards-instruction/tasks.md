# Tasks: Phase 4 — Faculty: Dashboards & Instruction

**Input**: Design documents from `/specs/005-faculty-dashboards-instruction/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api-contracts.md, quickstart.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- All descriptions include exact file paths.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Route stubbing and store initialization.

- [x] T001 Register faculty route placeholders in `frontend/src/router/index.ts` using `StubComponent.vue` to prevent forward gaps.
- [x] T002 Create a skeleton Pinia store for faculty state in `frontend/src/stores/facultyStore.ts`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core UI component primitives and state scaffolding.

- [x] T003 [P] Implement the reusable `StatWidget.vue` component in `frontend/src/components/faculty/StatWidget.vue` for displaying metrics, counts, and icons following `DESIGN.md`.
- [x] T004 [P] Implement the reusable `CourseCard.vue` component in `frontend/src/components/faculty/CourseCard.vue` to display course code, title, credit hours, department badge, and action buttons.
- [x] T005 Initialize faculty store state and actions in `frontend/src/stores/facultyStore.ts` for managing active course selection and quiz builder drafts.

**Checkpoint**: Foundation ready - User Story 1 implementation can now begin.

---

## Phase 3: User Story 1 - Faculty Dashboard Overview (Priority: P1) 🎯 MVP

**Goal**: Authenticated faculty members view an overview of assigned courses, academic statistics, and quick shortcuts on their portal landing page.

**Independent Test**: Log in as a faculty user, verify automatic landing on `/faculty/dashboard`, displaying assigned courses from `useApiV1CoursesList`, stats from profile/courses, and empty states when applicable (`quickstart.md#scenario-1`).

### Implementation for User Story 1

- [x] T006 [US1] Implement `FacultyDashboard.vue` in `frontend/src/pages/FacultyDashboard.vue` with faculty welcome banner, teaching metric cards, and assigned courses grid using `useApiV1MeRetrieve` and `useApiV1CoursesList`.
- [x] T007 [P] [US1] Implement `FacultyCourses.vue` in `frontend/src/pages/FacultyCourses.vue` providing a full course listing with search/filter capabilities.
- [x] T008 [US1] Update `frontend/src/router/index.ts` to wire `/faculty/dashboard` and `/faculty/courses` and set default redirect for role `faculty` in `router.beforeEach`.

**Checkpoint**: User Story 1 is fully functional and testable independently as the MVP increment.

---

## Phase 4: User Story 2 - Faculty Course Dashboard (_v2) (Priority: P1)

**Goal**: Faculty access the dedicated `_v2` course command center to view course metadata, summary metrics, and deep-link navigation to materials, quizzes, assignments, and attendance.

**Independent Test**: Select a course, navigate to `/faculty/courses/:courseCode`, verify course hero header info, stats counters, and navigation cards (`quickstart.md#scenario-2`).

### Implementation for User Story 2

- [x] T009 [US2] Implement `FacultyCourseDashboard.vue` in `frontend/src/pages/FacultyCourseDashboard.vue` strictly following Stitch `_v2` guidelines with hero banner, metric cards, and module navigation tiles.
- [x] T010 [US2] Add unwired visual indicators for pending endpoints (e.g. attendance tracking, student roster) in `frontend/src/pages/FacultyCourseDashboard.vue` per Constitution Rule II.
- [x] T011 [US2] Update `frontend/src/router/index.ts` to wire the `/faculty/courses/:courseCode` route to `FacultyCourseDashboard.vue`.

**Checkpoint**: User Stories 1 and 2 are functional and testable.

---

## Phase 5: User Story 3 - Manage Course Materials (Priority: P2)

**Goal**: Faculty list, upload (PDF only, max 50MB), view AI indexing status, and soft-delete/remove instructional materials per course.

**Independent Test**: Upload a PDF file, verify indexing status badge, preview file link, and delete material (`quickstart.md#scenario-3`).

### Implementation for User Story 3

- [x] T012 [P] [US3] Implement `MaterialUploadModal.vue` in `frontend/src/components/faculty/MaterialUploadModal.vue` with client-side PDF validation (extension `.pdf`, MIME `application/pdf`, size <= 50MB) and title input.
- [x] T013 [US3] Implement `ManageCourseMaterials.vue` in `frontend/src/pages/ManageCourseMaterials.vue` with materials table, AI indexing status badges, upload modal integration, and deletion safety checks.
- [x] T014 [US3] Update `frontend/src/router/index.ts` to wire `/faculty/courses/:courseCode/materials` to `ManageCourseMaterials.vue`.

**Checkpoint**: User Stories 1, 2, and 3 are functional and testable.

---

## Phase 6: User Story 4 - Manage Quizzes & Question Editor (Priority: P2)

**Goal**: Faculty create, update, list, and delete quizzes with an interactive question builder supporting multiple-choice (MCQ) and essay questions with dynamic marks calculation and submission-lock safeguards.

**Independent Test**: Create a quiz with MCQ and essay questions, verify dynamic mark calculation, verify unique order numbering, submit, edit, and test submission-lock protection (`quickstart.md#scenario-4` and `#scenario-5`).

### Implementation for User Story 4

- [x] T015 [P] [US4] Implement `QuestionEditorItem.vue` in `frontend/src/components/faculty/QuestionEditorItem.vue` with prompt input, marks input, question type selector (`mcq` vs `essay`), 4 MCQ choice inputs, radio button for `correct_choice` (1-4), and essay notice.
- [x] T016 [US4] Implement `ManageQuizzes.vue` in `frontend/src/pages/ManageQuizzes.vue` displaying course quizzes list with duration, question count, create quiz shortcut, edit action, and delete confirmation with error handling.
- [x] T017 [US4] Implement `EditQuizQuestions.vue` in `frontend/src/pages/EditQuizQuestions.vue` providing unified quiz settings and question builder, supporting create and edit modes, dynamic mark summation, question reordering (order 0, 1, 2...), client validation, and submission-lock handling.
- [x] T018 [US4] Update `frontend/src/router/index.ts` to wire `/faculty/courses/:courseCode/quizzes`, `/faculty/courses/:courseCode/quizzes/create`, and `/faculty/courses/:courseCode/quizzes/:quizId/edit`.

**Checkpoint**: All user stories are independently functional.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: UX improvements, role verification, and cleanup.

- [x] T019 Verify JWT role guard enforcement across all `/faculty/*` routes in `frontend/src/router/index.ts`, ensuring unauthorized non-faculty users are redirected to `/403`.
- [x] T020 [P] Update navigation items and active state styling in `frontend/src/components/SideNavBar.vue` for faculty role to include links to Dashboard and My Courses.
- [x] T021 Execute quickstart validation scenarios in `specs/005-faculty-dashboards-instruction/quickstart.md` across all screens against live backend.
- [x] T022 [P] Run code linter and formatting checks across `frontend/src/` to ensure clean code standards.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately.
- **Foundational (Phase 2)**: Depends on Setup completion - blocks all user stories.
- **User Stories (Phase 3+)**: All depend on Foundational completion.
  - User Story 1 (P1) is the MVP and should be completed first.
  - User Story 2 (P1) builds on US1 navigation.
  - User Story 3 (P2) and User Story 4 (P2) can proceed independently after US2.
- **Polish (Phase 7)**: Depends on all user stories being complete.

### Within Each User Story

- Pinia store extensions / components before page layouts.
- Modal/Sub-components before parent views.
- Router wiring as the final integration step for each story.

---

## Parallel Opportunities

- T003 (`StatWidget.vue`) and T004 (`CourseCard.vue`) can be implemented in parallel.
- T007 (`FacultyCourses.vue`) can be built in parallel with T006 (`FacultyDashboard.vue`).
- T012 (`MaterialUploadModal.vue`) and T015 (`QuestionEditorItem.vue`) can be built in parallel.
- T020 (`SideNavBar.vue` update) and T022 (linter) can run concurrently with verification.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Setup and Foundational phases.
2. Implement User Story 1 (Faculty Dashboard Overview).
3. Validate and demo User Story 1 (`quickstart.md#scenario-1`).

### Incremental Delivery

1. Verify foundation + US1 (Faculty Dashboard MVP).
2. Add US2 (Course Dashboard `_v2`).
3. Add US3 (Manage Course Materials).
4. Add US4 (Manage Quizzes & Question Editor).
5. Run cross-cutting verification (role guards & end-to-end testing).
