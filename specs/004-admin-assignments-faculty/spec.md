# Feature Specification: Phase 3 — Admin: Assignments, Faculty Mapping

**Feature Branch**: `[004-admin-assignments-faculty]`

**Created**: 2026-07-10

**Status**: Draft

**Input**: User description: "Phase 3 — Admin: Assignments, Faculty Mapping"

## Clarifications

### Session 2026-07-10
- Q: What type of grading system is used for assignments? → A: Admin has read-only access to submissions and cannot grade them.
- Q: Do Admins need the ability to bulk-assign faculty to multiple courses at once, or is it strictly one-by-one? → A: One-by-one assignment only.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Manage Course-Faculty Assignments (Priority: P1)

As an Admin, I need to assign faculty members to specific courses and manage these assignments, so that the right instructors have access to manage their course materials and grades.

**Why this priority**: Essential prerequisite. Instructors cannot manage assignments or grades until they are assigned to a course.

**Independent Test**: Can be fully tested by assigning a faculty member to a course and verifying that the faculty member appears in the course's faculty list.

**Acceptance Scenarios**:

1. **Given** a valid course code, **When** I view the course faculty list, **Then** I see all currently assigned faculty members.
2. **Given** an active faculty member and a course, **When** I create a course-faculty assignment, **Then** the faculty member is successfully linked to the course.
3. **Given** an existing course-faculty assignment, **When** I deactivate it, **Then** the assignment is marked inactive without being hard-deleted.

---

### User Story 2 - Manage Course Assignments (Priority: P2)

As an Admin, I need to view, create, update, and delete assignments for any course, so that I can oversee the coursework structure across the institution.

**Why this priority**: Core functionality for course management. Assignments are the primary method of assessing student progress.

**Independent Test**: Can be fully tested by creating an assignment for a course and verifying it appears in the course's assignment list.

**Acceptance Scenarios**:

1. **Given** a course with existing assignments, **When** I view the assignment list, **Then** I see all assignments with their titles, due dates, and status.
2. **Given** valid assignment details, **When** I create a new assignment, **Then** the assignment is saved and associated with the course.
3. **Given** an existing assignment, **When** I edit its details or soft-delete it, **Then** the changes are reflected and the assignment status is updated accordingly.

---

### User Story 3 - Oversee Assignment Submissions (Read-Only) (Priority: P3)

As an Admin, I need to view all student submissions for a specific assignment, so that I can oversee grading progress and have visibility into coursework completion.

**Why this priority**: Important for administrative oversight and tracking student engagement across the institution.

**Independent Test**: Can be fully tested by viewing the submission list for an assignment and verifying that all submissions and their grading statuses are visible in read-only mode.

**Acceptance Scenarios**:

1. **Given** an assignment with student submissions, **When** I view the submissions list, **Then** I see all submissions, the submitting students, and their current grading status.
2. **Given** any submission, **When** I view its details, **Then** I cannot edit or update the assigned grade.

### Edge Cases & Resolutions

- **Deactivated Faculty Assignment**: Deactivated faculty members MUST be filtered out of the selection dropdown/search results, preventing admins from assigning them.
- **Due Date in the Past**: If an assignment is created with a due date in the past, the system MUST show a warning confirmation dialog before saving, but allow it to proceed. The assignment will immediately display as "Overdue" for students.
- **Removed Student Submissions**: If a student is removed/unenrolled from a course after submitting, their submission records MUST remain visible in the admin list but flagged with a "Dropped" status badge.

## Requirements *(mandatory)*

### Functional Requirements

### Functional Requirements

- **FR-001**: System MUST allow admins to list, assign (one-by-one), update, and deactivate faculty members for specific courses.
- **FR-002**: System MUST use soft deletion for deactivating course-faculty assignments by updating the record's `is_active` flag to `false`.
- **FR-003**: System MUST allow admins to list, create, update, and delete assignments for a course. Creating or updating an assignment requires a Title, Description, and Due Date (date and time).
- **FR-004**: System MUST allow admins to view all student submissions for a specific assignment. The submission list MUST support client-side pagination (defaulting to 25 items per page) and status filtering.
- **FR-005**: System MUST enforce read-only access for admins viewing assignment submissions and grades, explicitly disabling all grading controls and showing a persistent "Read-Only View" banner.
- **FR-006**: The UI MUST derive the Admin role from the user context (JWT claims) to authorize access to these management pages.
- **FR-007**: Pages MUST clearly indicate any interactive elements that are planned but not yet functional by rendering them in a disabled state with a tooltip stating "Not yet available".
- **FR-008**: System MUST display a global, dismissible toast notification displaying a user-friendly error message if any API request (e.g., assignment creation, faculty mapping) fails.

### Key Entities

- **CourseFaculty**: Represents the assignment of a faculty member to a specific course.
- **Assignment**: Represents a coursework task assigned to students in a course, with a title, description, and due date.
- **Submission**: Represents a student's response to an Assignment, including the uploaded file/content and the grade received.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Admins can successfully assign a faculty member to a course in under 30 seconds.
- **SC-002**: Admins can view the list of assignments for a course and create a new assignment without encountering errors.
- **SC-003**: Admins can view a list of all submissions for an assignment and their grading statuses in read-only mode.
- **SC-004**: Deleting an assignment or faculty mapping successfully performs a soft delete rather than a hard delete, verifiable in the database.

## Assumptions

- The underlying Course and Faculty data structures (from Phase 2) exist and are accessible.
- Authentication and Admin role routing (from Phase 1) are fully functional.
- The UI design will adhere to the established design system tokens.
