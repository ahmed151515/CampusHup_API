# Research: Phase 2 — Admin

## Decision 1: Admin dashboard module list is hardcoded — no dynamic endpoint exists

**Decision**: The admin dashboard will render a static, hardcoded list of module
entry points (Departments, Faculty, Students, Courses, Curriculum). The component
must include a clearly visible comment and, in development mode, a UI notice
documenting that this is a stopgap rather than a dynamic backend response.

**Rationale**: A thorough review of `backend/schema.yaml` found no endpoint
that returns a list of available admin modules. The closest candidates
(`/api/v1/accounts/departments/`, `/api/v1/courses/`) are resource collection
endpoints, not module-discovery endpoints. Per the spec (FR-003) and `plan.md`,
hardcoding is acceptable as a stopgap but must be explicit.

**Alternatives considered**:
- Fetch department/course counts and infer modules: rejected because it adds
  fragile coupling and still does not provide a server-driven module list.
- Silently hardcode without a notice: rejected by the spec and constitution
  (flagging backend gaps is required).

---

## Decision 2: Slot reordering within a level is visual-only — no backend persistence

**Decision**: The drag-and-drop UI on the curriculum board will allow users to
reorder slots within a level column visually, but will not send any backend update
for within-level reordering. The board will show a persistent inline notice
stating that the displayed order is not saved.

**Rationale**: The `CourseSlot` schema definition in `backend/schema.yaml` contains
fields `id`, `curriculum_level`, `type`, `course`, `course_name`,
`eligible_courses`, `semester`, and `is_active`. There is no `order`, `position`,
or `sort_order` field. Sending a PATCH with a field the backend does not recognize
would be silently ignored at best; building a persistence call to a non-existent
field violates the constitution's requirement to surface backend gaps rather than
silently patch them.

**Alternatives considered**:
- Use a local-only sort key stored in browser state: rejected because it would
  not survive a page reload, creating a misleading UX.
- Skip reordering entirely: rejected because the spec explicitly includes
  within-level drag support; visual-only with disclosure is the spec-compliant
  middle ground.

---

## Decision 3: Faculty deactivation is per-assignment, not per-faculty-member

**Decision**: The Faculty detail page will display the faculty member's course
assignment history (list of `CourseFaculty` records). Each assignment record
includes a "Deactivate" action that calls
`PATCH /api/v1/courses/{course_code}/faculty/{id}/deactivate/`. There is no
global "deactivate faculty member" action — deactivation applies to individual
teaching assignments.

**Rationale**: `backend/schema.yaml` exposes:
- `GET/POST /api/v1/accounts/faculty/` — list and create faculty
- `GET/PUT/PATCH/DELETE /api/v1/accounts/faculty/{college_id}/` — manage faculty
  member record
- `GET/POST /api/v1/courses/{course_code}/faculty/` — list and create assignments
- `GET/PUT/PATCH/DELETE /api/v1/courses/{course_code}/faculty/{id}/` — manage
  assignment record
- `PATCH /api/v1/courses/{course_code}/faculty/{id}/deactivate/` — deactivate a
  specific assignment

There is no endpoint like `PATCH /api/v1/accounts/faculty/{college_id}/deactivate/`.
The `Faculty` schema (`college_id`, `department`, `first_name`, `last_name`,
`email`) has no `is_active` field to toggle.

**Alternatives considered**:
- Show a global "Deactivate Faculty" button calling the faculty member endpoint:
  rejected because no such action exists in the schema; building it would require
  a backend change.

---

## Decision 4: Slot level-move is persisted via PATCH on the slot endpoint

**Decision**: When a user drags a slot to a different level column and drops it,
the board sends `PATCH /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/`
with the new `curriculum_level` integer value to persist the level change. The
`{level_pk}` in the URL is the **source** level (required by the URL structure),
and the request body contains `curriculum_level: <target_level_id>`.

**Rationale**: The `CourseSlot` schema has a `curriculum_level` field (integer,
required) that links a slot to its level. The schema exposes a PATCH endpoint
for individual slots that accepts a `PatchedCourseSlot` body (all fields optional,
matches `curriculum_level` being present). Sending a PATCH with the new level ID
is the correct contract-driven approach for a level change.

**Alternatives considered**:
- DELETE the slot and POST a new one in the target level: rejected because it
  would assign a new ID and lose any eligible-course associations.
- Use PUT (full replacement): rejected because PATCH (partial update) is cleaner
  and avoids re-sending fields the user did not change.

---

## Decision 5: Elective slot eligible-course management is confirmed and supported

**Decision**: When editing an elective (`type: ELECTIVE`) slot, the edit view
will include an eligible-courses manager that lists current eligible courses and
allows adding or removing them.

**Rationale**: `backend/schema.yaml` exposes:
- `POST /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/`
  with `AddEligibleCourseRequest` body (sends a course code) to add a course.
- `DELETE /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/{course_code}/`
  to remove a course.

The `CourseSlot` schema includes `eligible_courses: array of string` as a
readable field. This confirms the backend fully supports this sub-feature.

**Alternatives considered**:
- Always show eligible-course management regardless of slot type: rejected because
  required slots don't have an eligible-course concept; showing it would be
  misleading.

---

## Decision 6: Admin route guard reuses the existing ProtectedRoute with a role check

**Decision**: Admin-only routes will be wrapped in a new `AdminRoute` component
that wraps `ProtectedRoute` and additionally checks that the JWT role claim is
`admin`. Any authenticated non-admin user who reaches an admin route is redirected
to `/403`.

**Rationale**: Phase 1 established `ProtectedRoute` for authenticated-only routes,
and role is available from the decoded JWT (same pattern as login routing per
Research Decision 3 in Phase 1). An additional role-check layer on top of the
existing guard is the minimal, reuse-compliant extension.

**Alternatives considered**:
- Separate login flow for admin: rejected because the login page already routes
  by role and there is no admin-specific auth endpoint.
- Check role on each page individually: rejected because a route-level guard
  ensures coverage even for new pages added later.

---

## Decision 7: Generic management page pattern is a shared component, not duplicated per resource

**Decision**: A single `ManagementPage` component (or set of hooks) parameterised
by resource configuration (endpoint, columns, form schema) will be created in
`frontend/src/components/management/` and used across all five admin CRUD
resources. Faculty management (Phase 3) will also consume these shared components.

**Rationale**: The spec, `plan.md`, and the project's cross-cutting notes all call
for a single shared management-page pattern rather than per-resource duplication.
TanStack Query (or equivalent) handles server state, React Hook Form + Zod handles
forms, and a generic table + modal shell handles list + form layout.

**Alternatives considered**:
- Copy-paste per resource: rejected as explicitly anti-pattern per the spec and
  constitution.
- Full generic framework (react-admin): rejected because it introduces a heavy
  dependency with its own conventions that conflict with the existing design system.

---

## Decision 8: Curriculum board uses @dnd-kit for drag-and-drop

**Decision**: The curriculum board drag-and-drop interactions (slot reorder within
level, slot move between levels, drop to trash zone) will be implemented using
`@dnd-kit/core` and `@dnd-kit/sortable`.

**Rationale**: `@dnd-kit` is the most widely adopted, accessible, and
TypeScript-friendly drag-and-drop library for React. It supports multi-container
sortable lists out of the box, which directly maps to the multi-column curriculum
board. It is also lighter than `react-beautiful-dnd` (which is deprecated) and
more composable than `react-dnd`.

**Alternatives considered**:
- `react-beautiful-dnd`: rejected because it is no longer actively maintained.
- `react-dnd`: rejected because it requires more boilerplate and has less
  TypeScript support out of the box.
- Native HTML5 drag-and-drop: rejected because accessibility and cross-browser
  consistency are significantly worse without a library.
