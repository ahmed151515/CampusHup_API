# Feature Specification: admin-core-management

**Feature Branch**: `[002-admin-core-management]`

**Created**: 2026-07-09

**Status**: Draft

**Input**: User description: "Phase 2 — Admin: Core Management"

## Clarifications

### Session 2026-07-09

- Q: Interaction & UX Flow for CRUD Operations: For creating and editing entities (Students, Faculty, etc.), what UI pattern should we use? → A: Modal dialogs (keeps user in context of the list view)
- Q: Data fetching strategy for list views: How should large lists be handled? → A: Client-side pagination (load all, paginate in UI)
- Q: Deletion constraints on Departments: What should happen if an Admin tries to delete a Department that still has Faculty or Courses assigned? → A: Prevent deletion and show error if Faculty/Courses are assigned

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Admin Dashboard (Priority: P1)

As an Admin, I want to view a centralized dashboard so that I can see an overview of the system state.

**Why this priority**: It is the entry point for the Admin role and provides essential navigation and status insights.

**Independent Test**: Can be tested by logging in as an Admin and verifying the dashboard loads with accurate summary data (if applicable) or core navigation links.

**Acceptance Scenarios**:

1. **Given** I am logged in as an Admin, **When** I navigate to the dashboard, **Then** I see the admin overview.

---

### User Story 2 - Manage Students (Priority: P1)

As an Admin, I want to manage student records (view, create, update, deactivate) so that I can maintain the student roster.

**Why this priority**: Core functionality for university management.

**Independent Test**: Can be tested independently by performing CRUD operations on the student endpoints.

**Acceptance Scenarios**:

1. **Given** I am on the Manage Students page, **When** I fill out the new student form and submit, **Then** a new student is created on the backend.
2. **Given** a student exists, **When** I choose to delete them, **Then** the system patches their status to deactivated rather than hard-deleting.

---

### User Story 3 - Manage Faculty (Priority: P1)

As an Admin, I want to manage faculty records (view, create, update, deactivate) so that I can maintain the faculty roster.

**Why this priority**: Core functionality for university management.

**Independent Test**: Can be tested independently by performing CRUD operations on the faculty endpoints.

**Acceptance Scenarios**:

1. **Given** I am on the Manage Faculty page, **When** I fill out the new faculty form and submit, **Then** a new faculty member is created on the backend.
2. **Given** a faculty member exists, **When** I choose to delete them, **Then** the system patches their status to deactivated rather than hard-deleting.

---

### User Story 4 - Manage Departments (Priority: P1)

As an Admin, I want to manage departments (view, create, update, delete) so that I can structure the university correctly.

**Why this priority**: Departments are required for organizing courses and faculty.

**Independent Test**: Can be tested independently by performing CRUD operations on the department endpoints.

**Acceptance Scenarios**:

1. **Given** I am on the Manage Departments page, **When** I create a department, **Then** it appears in the departments list.

---

### User Story 5 - Manage Courses (Priority: P1)

As an Admin, I want to manage courses (view, create, update, delete) so that I can build the university's course catalog.

**Why this priority**: Courses are foundational to enrollment and curriculum management.

**Independent Test**: Can be tested independently by performing CRUD operations on the course endpoints.

**Acceptance Scenarios**:

1. **Given** I am on the Manage Courses page, **When** I add a course, **Then** it is saved to the backend and listed in the course catalog.

---

### User Story 6 - Curriculum Board (Priority: P1)

As an Admin, I want to manage curriculums, levels, and slots via a Curriculum Board so that I can define degree requirements.

**Why this priority**: Curriculum definitions are required for student enrollments and graduations.

**Independent Test**: Can be tested independently by interacting with curriculum endpoints (creating curriculums, levels, and adding eligible courses to slots).

**Acceptance Scenarios**:

1. **Given** I am on the Curriculum Board, **When** I define a new curriculum level and slot, **Then** the structure is saved correctly to the backend.

---

### Edge Cases

- What happens when an Admin tries to delete an active model (e.g. Student, Faculty)? The system must perform a soft-delete (patch `is_active=False`).
- How does the system handle failed backend requests (e.g. 500 errors or network failure)? The UI must show a visible error indicator.
- What happens if a non-Admin user tries to access these routes? The app should block access based on the JWT role claims.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide an Admin Dashboard route and page.
- **FR-002**: System MUST provide a Manage Students interface integrated with `/accounts/students/` backend endpoints.
- **FR-003**: System MUST provide a Manage Faculty interface integrated with `/accounts/faculty/` backend endpoints.
- **FR-004**: System MUST provide a Manage Departments interface integrated with `/accounts/departments/` backend endpoints.
- **FR-005**: System MUST provide a Manage Courses interface integrated with `/courses/` backend endpoints.
- **FR-006**: System MUST provide a Curriculum Board interface integrated with `/courses/curriculum/` backend endpoints.
- **FR-007**: System MUST implement Soft Deletes for any model with an `is_active` attribute (e.g. patching `is_active=False` instead of DELETE).
- **FR-008**: System MUST build UI components strictly based on backend data structures and MUST NOT use mock data.
- **FR-009**: System MUST use Modal dialogs for creation and editing of records to keep the user in the context of the list view.
- **FR-010**: System MUST implement client-side pagination for all list views (load all records from backend, paginate in UI).
- **FR-011**: System MUST prevent deletion of a Department if it has Faculty or Courses assigned, and show a clear error message to the user.

### Key Entities *(include if feature involves data)*

- **Student**: User with student role, associated with academic records.
- **Faculty**: User with faculty role, associated with departments and courses.
- **Department**: Academic unit containing faculty and courses.
- **Course**: A catalog entry that students can enroll in.
- **Curriculum**: A structured plan of levels and course slots for graduation.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Admins can successfully view, create, edit, and deactivate/delete records for Students, Faculty, Departments, Courses, and Curriculums using the frontend.
- **SC-002**: 100% of "delete" operations on active-status models trigger a `PATCH` request with `active=False` rather than a `DELETE` request.
- **SC-003**: All Phase 2 pages load data directly from the backend without any hardcoded mock data.

## Assumptions

- Phase 1 (shell, navigation, authentication, state management) is complete, working, and handles JWT-based role routing correctly.
- The backend server is running and the endpoints listed in `backend_endpoints_index.md` are accurate and reachable.
- UI Design tokens from the root `DESIGN.md` are available to style the components.
