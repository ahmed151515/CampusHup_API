# Feature Specification: Faculty Dashboards & Instruction

**Feature Branch**: `005-faculty-dashboards-instruction`

**Created**: 2026-07-22

**Status**: Draft

**Input**: User description: "Phase 4 — Faculty: Dashboards & Instruction: Build Faculty Dashboard, Course Dashboard (Faculty — _v2 version only), Manage Course Materials, Manage Quizzes, Edit Quiz Questions."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Faculty Dashboard Overview (Priority: P1)

Faculty members log in and navigate to their personal faculty portal landing page to view an overview of their assigned courses, active schedule, and key metrics.

**Why this priority**: Core entry point for all faculty interactions across the platform.

**Independent Test**: Faculty can view list of assigned courses, navigate into any assigned course, and see summary widgets without error.

**Acceptance Scenarios**:

1. **Given** an authenticated user with Faculty role, **When** navigating to Faculty Dashboard, **Then** show assigned active courses list and high-level teaching statistics.
2. **Given** an unassigned or new faculty member, **When** viewing the dashboard, **Then** show clear empty states encouraging course selection or admin mapping checks.

---

### User Story 2 - Faculty Course Dashboard (_v2) (Priority: P1)

Faculty members access a dedicated hub for a specific course to oversee course activities, quick links for materials, quiz management, student rosters, and upcoming deadlines.

**Why this priority**: Primary workspace for managing teaching responsibilities for an individual course.

**Independent Test**: Selecting a course opens the `_v2` course dashboard displaying course header info, navigation tabs, and management cards.

**Acceptance Scenarios**:

1. **Given** a faculty member on course dashboard `_v2`, **When** selecting a course section, **Then** display relevant course details, enrolled student metrics, and shortcuts to materials/quizzes.
2. **Given** an invalid or unassigned course code, **When** attempting to access dashboard, **Then** display proper unauthorized or non-assigned notice.

---

### User Story 3 - Manage Course Materials (Priority: P2)

Faculty members upload, update, view, and delete instructional content and reference documents associated with a course.

**Why this priority**: Essential for distributing lecture notes, reading files, and learning materials to students.

**Independent Test**: Faculty can add a material item with file or link, view it in the course list, edit metadata, and soft-delete/remove it.

**Acceptance Scenarios**:

1. **Given** faculty on Manage Course Materials page for a course, **When** creating a material with title and attachment/link, **Then** material appears in list immediately.
2. **Given** an existing course material, **When** faculty selects edit/delete, **Then** changes persist and deleted items disappear from active list.

---

### User Story 4 - Manage Quizzes & Question Editor (Priority: P2)

Faculty members construct, configure, edit, and manage quizzes including setting time limits, points, due dates, and editing individual quiz questions and choices.

**Why this priority**: Required for academic evaluation and knowledge testing.

**Independent Test**: Faculty can create a quiz draft, add multiple-choice/essay questions, configure settings, and publish/edit questions.

**Acceptance Scenarios**:

1. **Given** faculty on Manage Quizzes page, **When** creating a new quiz with start/due date and duration, **Then** quiz is listed under course quizzes.
2. **Given** a quiz draft, **When** faculty opens Edit Quiz Questions, **Then** questions can be added, modified, or removed with point allocations.

---

### Edge Cases

- What happens when a faculty member attempts to access materials/quizzes for a course they do not instruct?
  - System must block access and render permission notice.
- How does the system handle material file upload limits or failed storage responses?
  - System must present inline validation and error notices without crashing the page shell.
- What happens if a quiz is edited while students are actively taking it?
  - System must restrict editing of question structure for published active quizzes or display clear warnings.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST display a personalized Faculty Dashboard containing assigned courses and summary metrics for authenticated Faculty users.
- **FR-002**: System MUST provide a unified Course Dashboard (`_v2`) for faculty to navigate course-specific modules (Materials, Quizzes, Submissions, Roster).
- **FR-003**: System MUST enable faculty to list, upload, update, and soft-delete course materials per assigned course.
- **FR-004**: System MUST allow faculty to create, update, list, and soft-delete quizzes per course.
- **FR-005**: System MUST allow faculty to add, edit, reorder, and remove quiz questions and options within the quiz editor.
- **FR-006**: System MUST enforce role-based access control based on JWT token, preventing non-assigned users from modifying course contents.

### Key Entities

- **Faculty Dashboard Overview**: Summary representation of faculty assignments, quick actions, and course shortcuts.
- **Course Material**: Instructional entity belonging to a course (title, description, file/link URL, upload timestamp, active status).
- **Quiz**: Assessment entity associated with a course (title, description, duration_minutes, total_points, due_date, active status).
- **Quiz Question**: Individual question within a quiz (text, type, points, options list, correct answer key).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Faculty members can locate and navigate to any assigned course dashboard in under 2 clicks.
- **SC-002**: Course materials management actions (upload/update/delete) complete visual feedback within 1 second.
- **SC-003**: Faculty can build and publish a standard 10-question quiz in under 5 minutes.
- **SC-004**: 100% of unwired or pending API integrations display clear, non-disruptive visual indicators per project constitution.

## Assumptions

- Authenticated user's faculty identity and assigned course list are derived from JWT token and backend me/courses endpoints.
- Design tokens and component styling strictly follow repo-root `DESIGN.md` and Stitch `_v2` design guidelines.
- Frontend uses Vue Query API hooks generated under `frontend/src/api/`.
