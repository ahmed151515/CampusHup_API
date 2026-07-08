# Tasks: phase1-foundation

**Input**: Design documents from `/specs/001-phase1-foundation/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create Vue 3 project structure in `frontend/` directory (if not exists)
- [x] T002 Initialize package.json with Vue 3, Vue Router, Pinia, and Axios dependencies in `frontend/`
- [x] T003 Configure TypeScript and Vite build tools in `frontend/vite.config.ts` and `frontend/tsconfig.json`
- [x] T004 Setup global Vanilla CSS file with design tokens from `DESIGN.md` in `frontend/src/assets/main.css`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Initialize Vue app and global styles in `frontend/src/main.ts`
- [x] T006 Initialize Vue Router instance in `frontend/src/router/index.ts`
- [x] T007 Initialize Pinia instance in `frontend/src/main.ts`
- [x] T008 Create base Axios API client configuration in `frontend/src/services/api.ts`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Authentication and Session Management (Priority: P1) 🎯 MVP

**Goal**: Users must be able to log in, establish a session with their role derived from JWT, and request/confirm password resets.

**Independent Test**: Can be fully tested by attempting to log in, viewing role-based state, and executing password reset flow.

### Implementation for User Story 1

- [x] T009 Create AuthStore in `frontend/src/stores/auth.ts` implementing state and login/logout actions
- [x] T010 Create AuthService in `frontend/src/services/auth.ts` for API calls to login/reset endpoints
- [x] T011 Create Login page component in `frontend/src/pages/Login.vue`
- [x] T012 Create Reset Password request page in `frontend/src/pages/ResetPassword.vue`
- [x] T013 Create Reset Password confirmation page in `frontend/src/pages/ResetPasswordConfirm.vue`
- [x] T014 Register Auth routes in `frontend/src/router/index.ts`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Application Shell and Navigation (Priority: P1)

**Goal**: Users experience a consistent shell with role-branded SideNavBar and functional TopNavBar.

**Independent Test**: Log in as different roles to verify SideNavBar branding and TopNavBar presence.

### Implementation for User Story 2

- [x] T015 Create TopNavBar component in `frontend/src/components/TopNavBar.vue`
- [x] T016 Create SideNavBar component in `frontend/src/components/SideNavBar.vue` with role-based logic from AuthStore
- [x] T017 Create MainLayout component wrapping TopNavBar and SideNavBar with router-view in `frontend/src/components/MainLayout.vue`
- [x] T018 Update `frontend/src/App.vue` to use MainLayout for authenticated routes and empty layout for Auth pages

**Checkpoint**: User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Comprehensive Routing Skeleton (Priority: P2)

**Goal**: Navigate to any planned page; unbuilt pages show a "not yet available" stub.

**Independent Test**: Navigate to various app URLs and verify real pages or stubs load.

### Implementation for User Story 3

- [x] T019 Create generic StubComponent in `frontend/src/components/StubComponent.vue` displaying "not yet available"
- [x] T020 Register all Phase 2-8 application routes mapped to StubComponent in `frontend/src/router/index.ts`
- [x] T021 Implement route guards in `frontend/src/router/index.ts` to redirect `/` to role-specific dashboard and protect routes based on role

**Checkpoint**: All routing stubs should be functional

---

## Phase 6: User Story 4 - Error States (Priority: P2)

**Goal**: Clear informative error pages for 403, 404, 500 errors.

**Independent Test**: Navigate to restricted or invalid routes to view error pages.

### Implementation for User Story 4

- [x] T022 Create Unauthorized (403) page component in `frontend/src/pages/Unauthorized.vue`
- [x] T023 Create Not Found (404) page component in `frontend/src/pages/NotFound.vue`
- [x] T024 Create Server Error (500) page component in `frontend/src/pages/ServerError.vue`
- [x] T025 Register error routes and implement 404 fallback routing in `frontend/src/router/index.ts`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T026 Review all components to ensure Vanilla CSS design tokens from `DESIGN.md` are accurately applied
- [x] T027 Code cleanup and linting in `frontend/src/`
- [x] T028 Run quickstart.md validation to verify end-to-end routing and auth flows

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion
- **User Stories (Phase 3-6)**: Depend on Foundational phase completion
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (Auth)**: Independent
- **US2 (Shell)**: Depends on US1 (AuthStore role logic)
- **US3 (Routing)**: Depends on US2 (MainLayout wrapper for authenticated routes)
- **US4 (Errors)**: Independent, but routing relies on US3 structure

### Parallel Opportunities

- Setup tasks (T003, T004) can run in parallel
- UI Components (T011-T013, T015-T016, T019, T022-T024) can be developed in parallel across user stories once Foundational is done.

## Implementation Strategy

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 (Auth) → Test Login/Reset → MVP
3. Add US2 (Shell) → Test Shell branding and Layout
4. Add US3 (Routing Stubs) → Test Navigation
5. Add US4 (Error Pages) → Test Error Flows

## Phase 8: Convergence

- [x] T029 Add search input and notifications indicator to TopNavBar component per FR-005 (partial)

## Phase 9: API Configuration & Integration

**Goal**: Configure the frontend to connect to the real backend and update the login flow.

- [x] T030 [P] Create `frontend/.env` with `VITE_API_BASE_URL` configuration
- [x] T031 [P] Configure proxy settings in `frontend/vite.config.ts` for development
- [x] T032 Update `frontend/src/services/auth.ts` to use `/accounts/auth/login/` with `college_id` instead of generic mocked endpoints
- [x] T033 Update `frontend/src/pages/Login.vue` to prompt for College ID instead of Username or Email

## Phase 10: Convergence & Completion

**Goal**: Resolve remaining specification gaps and integrate newly discovered backend endpoints.

- [x] T034 Wire `frontend/src/pages/ResetPassword.vue` to `/api/v1/accounts/auth/password-reset/` using College ID
- [x] T035 Wire `frontend/src/pages/ResetPasswordConfirm.vue` to `/api/v1/accounts/auth/password-reset/confirm/`
- [x] T036 Update `frontend/src/services/auth.ts` to include reset password endpoints
- [x] T037 Disable unwired Search and Notifications in `frontend/src/components/TopNavBar.vue` per FR-005 and Constitution II
