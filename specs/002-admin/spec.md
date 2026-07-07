# Feature Specification: Phase 2 — Admin

**Feature Branch**: `002-admin`

**Created**: 2026-07-06

**Status**: Draft

**Input**: User description: "read the plan.md and create the spec for the Phase 2 — Admin"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Navigate Administrative Modules From the Dashboard (Priority: P1)

An administrator signs in and immediately sees the admin dashboard, which presents
all available administrative modules as actionable entry points. From the dashboard,
the admin can navigate to any module management page.

**Why this priority**: The dashboard is the root of every admin workflow; every other
admin page is only reachable once this navigation layer exists and works correctly.

**Independent Test**: Can be fully tested by signing in as an admin user, confirming
that the dashboard renders module entry points, and verifying that each entry
navigates to the expected management page.

**Acceptance Scenarios**:

1. **Given** an authenticated admin user, **When** they open the admin dashboard,
   **Then** they see a set of entry points covering all available administrative
   modules (e.g. Departments, Faculty, Students, Courses, Curriculum).
2. **Given** the admin is on the dashboard, **When** they select a module entry
   point, **Then** the system navigates them to that module's management page.
3. **Given** the module list is driven by the backend, **When** the endpoint is
   unavailable or returns no data, **Then** the dashboard clearly indicates the
   failure rather than silently showing a hardcoded list as if it were live data.

---

### User Story 2 - Manage Academic Records Via CRUD Management Pages (Priority: P1)

An administrator can create, browse, edit, and delete records for Departments,
Faculty members, Students, Courses, and course-faculty assignments. Each list
paginates if the backend returns paginated data, and destructive actions require
confirmation before proceeding.

**Why this priority**: Record management is the core administrative function; all
other admin-specific pages depend on records existing and being maintained here.

**Independent Test**: Can be fully tested for any single resource type by creating a
record, verifying it appears in the list, editing it, and deleting it — independently
of other resource types.

**Acceptance Scenarios**:

1. **Given** an admin is on a management page, **When** they open the Add form and
   submit valid data, **Then** a new record is created and appears in the list.
2. **Given** an admin is on a management page, **When** the backend returns a
   paginated result, **Then** the list respects pagination and does not flatten all
   records into a single page.
3. **Given** an admin selects Edit on a record, **When** the form opens,
   **Then** it is pre-populated with the record's current values, and submitting
   changes updates only the fields that were modified.
4. **Given** an admin selects Delete on a record, **When** the confirmation is
   accepted, **Then** the record is removed from the list.
5. **Given** an admin attempts to delete a record that the backend rejects due to
   related data (e.g. active enrollments), **When** the error is returned,
   **Then** the admin sees the backend's actual reason rather than a generic
   failure message.
6. **Given** a resource with additional management features beyond basic CRUD
   (e.g. Course, Student), **When** the admin selects that record, **Then** the
   system navigates to a dedicated details page for that resource.

---

### User Story 3 - Review and Manage Resource-Specific Details (Priority: P2)

An administrator can open a details page for resources that have actions beyond
basic CRUD, such as managing course prerequisites, assigning a curriculum to a
student, triggering a GPA refresh, viewing courses under a department, or reviewing
a faculty member's assignment history.

**Why this priority**: These per-resource management actions are dependent on the
corresponding records existing and being accessible from the management page list.

**Independent Test**: Can be fully tested per resource type by opening its details
page and verifying that resource-specific fields and actions render and operate
correctly.

**Acceptance Scenarios**:

1. **Given** an admin opens a Department details page, **When** the page loads,
   **Then** all department fields and the list of courses belonging to that
   department are visible.
2. **Given** an admin opens a Course details page, **When** they add or remove a
   prerequisite course, **Then** the change is reflected in the prerequisite list
   and persisted.
3. **Given** an admin opens a Student details page, **When** they assign a
   curriculum, **Then** the student is linked to that curriculum.
4. **Given** an admin opens a Student details page, **When** they trigger a GPA
   refresh, **Then** the system initiates the refresh and provides visible feedback
   on the outcome.
5. **Given** an admin opens a Faculty details page, **When** the page loads,
   **Then** the faculty member's course assignment history and deactivation action
   are both accessible.

---

### User Story 4 - Manage Curriculum Structure Using a Board Layout (Priority: P2)

An administrator can view and edit a curriculum using a column-per-level board
layout. They can add course slots within a level, drag slots to reorder them or
move them to another level, and delete slots by dragging them to a trash zone.

**Why this priority**: Curriculum management requires a dedicated interaction model
different from the generic management page pattern; it unlocks the ability to
structure academic programs for students.

**Independent Test**: Can be fully tested by opening any curriculum board, adding a
slot, dragging it between levels, and dragging it to the trash zone to confirm
deletion.

**Acceptance Scenarios**:

1. **Given** an admin opens the curriculum details page, **When** it loads,
   **Then** the curriculum-level info is shown at the top and course slots are
   organized into columns, one per academic level, ordered by level number.
2. **Given** an admin selects "Add Slot" within a level column, **When** they
   complete the form, **Then** the new slot appears in that column with course
   identity and slot type (required/elective) visible.
3. **Given** an admin drags a slot to a different level column, **When** the drop
   completes, **Then** the slot's level association is updated on the backend.
4. **Given** an admin drags a slot within its current level column, **When** the
   backend does not persist slot order, **Then** the UI indicates clearly that the
   visual reordering is not saved rather than silently discarding it.
5. **Given** an admin is dragging a slot, **When** the drag begins, **Then** a
   trash drop zone becomes visible; dropping the slot on it permanently removes
   the slot after confirmation.
6. **Given** an elective slot may carry its own eligible-course list, **When** the
   admin edits that slot, **Then** they can manage the list of eligible courses for
   that elective if the backend exposes this capability.

---

### Edge Cases

- The backend may not expose a dynamic module-list endpoint for the dashboard;
  if it doesn't, this must be flagged and the hardcoding documented explicitly
  rather than treated as the intended design.
- Deleting a record that has related data must surface the backend's actual error
  rather than silently failing or showing a generic message.
- Not every resource type has a details page; resources with nothing beyond CRUD
  should not navigate to a separate page — only resources with confirmed extra
  actions do.
- Elective slot eligible-course management may or may not exist as a backend
  capability; the UI must verify before building this sub-feature.
- Slot reordering within a level may be visual-only if the backend has no order
  field; this must be clearly communicated rather than implied as persisted.
- Moving a slot between levels sends a backend update; this must only be triggered
  on drop completion, not during intermediate drag states.
- Forms must reflect required vs. optional fields as returned by the backend, not
  as assumed from the visible data shape.
- Partial updates on edit forms must only be used where the backend supports it
  (PATCH vs PUT distinction must be verified per endpoint).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide an admin dashboard that presents entry points
  for all available administrative modules.
- **FR-002**: The system MUST navigate the admin user to the correct management
  page when any module entry point is selected.
- **FR-003**: The system MUST surface a visible failure or hardcoding notice if the
  module list cannot be loaded dynamically from the backend.
- **FR-004**: The system MUST provide management pages for Departments, Faculty
  members, Students, Courses, and course-faculty assignments following a common
  pattern: Add, List, Edit, Delete.
- **FR-005**: The system MUST paginate management page record lists when the backend
  returns paginated results.
- **FR-006**: The system MUST open the Add form with fields matching the create
  endpoint's accepted payload, distinguishing required from optional fields.
- **FR-007**: The system MUST pre-populate the Edit form from the selected record's
  current values and submit only changed fields when the backend supports partial
  update.
- **FR-008**: The system MUST require explicit confirmation before executing a
  delete action on any record.
- **FR-009**: The system MUST display the actual backend error reason when a
  deletion is rejected due to related records or constraints.
- **FR-010**: The system MUST navigate to a resource-specific details page only for
  resources that have confirmed additional management actions beyond CRUD.
- **FR-011**: The system MUST provide a Department details page that shows all
  department fields and the list of courses belonging to that department.
- **FR-012**: The system MUST provide a Course details page that shows all course
  fields and supports add and remove actions for course prerequisites.
- **FR-013**: The system MUST provide a Student details page that shows all student
  fields and supports curriculum assignment and GPA refresh actions.
- **FR-014**: The system MUST provide a Faculty details page that shows all faculty
  fields and supports viewing course assignment history and triggering a deactivation
  action.
- **FR-015**: The system MUST provide a Curriculum details page using a board layout
  with one column per academic level, ordered by level number.
- **FR-016**: The system MUST display each course slot in its level column with
  enough information to identify the course and its type (required or elective).
- **FR-017**: The system MUST provide an "Add Slot" action per level column that
  opens a form for creating a new slot.
- **FR-018**: The system MUST support drag-and-drop reordering of slots within a
  level column.
- **FR-019**: The system MUST support drag-and-drop movement of slots between level
  columns, persisting the level change to the backend on drop completion.
- **FR-020**: The system MUST reveal a trash drop zone during an active slot drag
  and delete the slot when dropped there, after confirmation.
- **FR-021**: The system MUST indicate clearly when slot reordering within a level
  is not persisted because the backend has no order field for slots.
- **FR-022**: The system MUST support managing the list of eligible courses for
  elective slots if the backend exposes this capability.
- **FR-UI-001**: User-facing screens MUST show human-readable labels and names
  rather than raw IDs or opaque backend codes unless explicitly defined as
  user-facing.
- **FR-UI-002**: Any backend-returned user document intended for viewing MUST
  open in an in-page PDF viewer.
- **FR-UI-003**: The frontend MUST honor `DESIGN.md`, including RTL behavior,
  logical CSS properties, and shared visual rules.
- **FR-UI-004**: During development, the frontend MUST call the API through the
  localhost backend by default unless the user explicitly selects another
  environment.
- **FR-UI-005**: The frontend MUST keep the API base URL in centralized
  configuration so environment changes do not require scattered code edits.

### Key Entities

- **Admin Dashboard Module**: An entry point on the admin dashboard representing
  one administrative area; ideally loaded from the backend rather than hardcoded.
- **Department**: An organizational unit that groups courses; has a detail view
  that includes its associated courses.
- **Faculty Member**: A user of Faculty role who can be assigned to courses; has a
  detail view with assignment history and a deactivation action.
- **Student**: A user of Student role enrolled in academic programs; has a detail
  view supporting curriculum assignment and GPA refresh.
- **Course**: An academic unit offered within a department; has a detail view for
  managing prerequisite relationships.
- **Course-Faculty Assignment**: A relationship record linking a faculty member to
  a course; managed through its own management page.
- **Curriculum**: An academic program definition; displayed as a board of level
  columns and course slots.
- **Curriculum Level**: A stage within a curriculum grouping course slots; shown as
  a board column ordered by level number.
- **Course Slot**: A position in a curriculum level for a specific course; carries
  type (required or elective) and optionally an eligible-course list for electives.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Admins can open the dashboard and navigate to any module management
  page within 5 seconds of landing on the dashboard.
- **SC-002**: 95% of record creation attempts through management page Add forms
  succeed on the first submission when valid data is provided.
- **SC-003**: 100% of delete confirmation dialogs prevent accidental deletion by
  requiring an explicit action before removal.
- **SC-004**: Backend rejection errors for blocked deletions are surfaced to the
  admin as readable explanations in 100% of cases.
- **SC-005**: The curriculum board renders all levels and slots for any curriculum
  with up to 10 levels and 50 slots without visible layout failure.
- **SC-006**: Drag-and-drop slot movement between levels completes a backend
  persistence call in 100% of successful drop events.
- **SC-007**: 95% of admin users can complete a full create-edit-delete cycle for
  any supported resource type without requiring external guidance.

## Assumptions

- The Admin role is a distinct authenticated user type with a role-based home page
  separate from Faculty and Student home pages.
- The Curriculum management page is the only admin module that uses a board layout;
  all other modules follow the generic CRUD management page pattern.
- Departments, Faculty, Students, Courses, and course-faculty assignment are all
  managed through the generic management page pattern; Curriculum is the exception.
- The backend provides resource-specific detail and action endpoints for each
  resource type; the existence of each action is verified against the schema before
  building the corresponding UI.
- Drag-and-drop on the curriculum board is a UI-level interaction; backend
  persistence for slot-level changes happens at drop completion, not during dragging.
- Whether slot order within a level is persisted depends entirely on whether the
  backend has an order or position field on the slot model; this must be confirmed
  before building a persistence call.
- The curriculum board component built for this phase will be reused in Phase 4
  (Student Study Plan) in a read-only variant, so it must be built as a shared
  component that accepts a read-only mode flag.
- `backend/schema.yaml` is the contract source of truth; backend code inspection
  is only for ambiguity resolution and does not authorize backend edits.
- Frontend API integration defaults to localhost in development, and the base
  URL is managed from a single shared configuration location.
