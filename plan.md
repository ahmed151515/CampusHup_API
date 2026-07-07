# CampusHub Frontend Implementation Plan

This plan describes, page by page, what each screen must contain and how it should behave. The implementing agent has direct access to `schema.yaml` and the backend source code, so exact endpoint paths, field names, and serializer shapes are **not hardcoded here** — the agent should resolve those from the schema/backend directly. This document instead focuses on intent: what data the page needs, what the user should see, and what edge cases to handle, so nothing gets lost in translation.

Grouped by the same phases used in the original spec. Use as input to `/speckit.specify` / `/speckit.plan`.

---

## Phase 1 — Shared Pages

### 1. Login
**Contains:**
- College ID input (text).
- Password input (masked).
- Show/Hide Password toggle — client-side only, no API call.
- Login button — submits credentials, stores returned tokens, redirects to the correct dashboard based on the authenticated user's role.
- Forgot Password link — navigates to Reset Password page.

**Behavior notes:**
- On failed login, surface the API's actual error message rather than a generic one — check the backend's error response shape for invalid credentials.
- Token refresh happens silently in the background; no visible UI for it.
- Role-based redirect: confirm where the role is available (profile response vs. login response itself) so the redirect doesn't require an extra round trip.

### 2. Reset Password
**Contains:**
- College ID input only. (Confirmed: no email option — backend only accepts College ID for this flow.)
- Submit button — triggers the reset request and shows a confirmation message.

**Behavior notes:**
- Check backend logic for whether it reveals if a College ID exists or not; match the UI messaging to that behavior (don't imply existence if the backend deliberately obscures it, and vice versa).

### 3. Reset Password Confirmation
**Contains:**
- New Password input.
- Confirm Password input — client-side match check before submit.
- Password requirements list — pull the real validator rules from the backend (Django's configured password validators), not assumed defaults, and ideally reflect them as a live checklist as the user types.
- Submit button — sends the reset code (read automatically from the URL query string) plus the new password.

**Behavior notes:**
- Handle an expired or invalid code gracefully with a clear message and a way back to Reset Password.
- Surface field-level validation errors returned by the backend if the password fails a rule not shown in the checklist.

### 4. Chat Groups
**Contains:**
- List of all chat groups the authenticated user belongs to.
- Each entry displays: Course Name, Course Code.
- Clicking an entry opens that group's Chat Conversation page.
- Empty state for a user with no chat groups.

### 5. Chat Conversation
**Contains:**
- Header showing Course Name and Course Code for the open conversation.
- Messages area showing full history, each message attributed to its sender with a timestamp.
- Message input field + Send button.

**Behavior notes:**
- Determine from the backend whether messages arrive in real time via WebSocket or need polling, and match the implementation to that — don't assume.
- Distinguish the current user's own messages visually from others' (e.g. alignment or color) using whatever identifies "me" in the message payload.
- Handle empty conversation state and loading state separately.

### 6. Profile
**Contains:**
- Every field returned by the profile endpoint for the current user, displayed read-only.

**Behavior notes:**
- The response shape differs by role (Admin / Faculty / Student). Render this page generically off whatever fields are actually present rather than hardcoding one role's field list — check the backend serializer for each role to confirm nested structures (e.g. a student's academic info block) and render those appropriately, not just flat fields.
- No edit controls anywhere on this page.

### 7. Unauthorized (403)
**Contains:**
- "Permission denied" message.
- Short explanation that access is restricted.
- "Go Back" button (browser history).
- "Go Home" button — routes to the dashboard appropriate for the user's actual role, not a fixed path.

**Behavior notes:** Trigger this on any 403 API response and on client-side route guards that block access before a request is even made.

### 8. Not Found (404)
**Contains:**
- "Not Found" message.
- Short explanation.
- "Go Home" button — role-appropriate dashboard.

**Behavior notes:** Trigger on both unmatched frontend routes and 404 API responses on direct-linked detail pages (e.g. an old bookmark to a deleted record).

### 9. Server Error (500)
**Contains:**
- "Server Error" message.
- Short explanation that something unexpected happened.
- "Retry" button — re-attempts the failed action/request, not necessarily a full page reload.
- "Go Home" button.

**Behavior notes:** Trigger on 5xx responses and unhandled client-side exceptions during data loading.

---

## Phase 2 — Admin

### 1. Dashboard
**Contains:**
- A set of cards/buttons, one per administrative module (e.g. Departments, Faculty, Students, Courses, Curriculum), each navigating to its management page.

**Behavior notes:**
- The spec calls for this list to be "dynamically loaded from the backend." Check whether such an endpoint actually exists in the schema/backend. If it doesn't yet, flag this back rather than silently hardcoding the module list — hardcoding is an acceptable stopgap but should be a visible, documented decision, not an assumption baked in silently.

### 2. Management Pages (generic pattern — applies to Departments, Faculty, Students, Courses, and course-faculty assignment)
**Contains:**
- Add button — opens a form for creating a new record; fields should match what the create endpoint actually accepts (check for required vs optional fields, and any fields that are write-only or auto-generated).
- List of records — paginated if the backend paginates; show the fields most useful for identifying a record at a glance (name/code/id), not necessarily every field.
- Edit action per record — opens a form pre-filled from the current record, submits only changed fields if the backend supports partial update.
- Delete action per record — confirm before deleting; handle the case where deletion is blocked by the backend due to related records (e.g. deleting a course that has active enrollments) by surfacing the actual error.
- Selecting a record opens its Details page **only when the resource has additional management features beyond basic CRUD** (e.g. a course has prerequisites; a student has curriculum assignment and GPA refresh) — resources with nothing extra can skip a separate details page and just use the edit form.

**Note:** Curriculum does not use this generic pattern — see 2.4 below.

### 3. Details Pages
**Contains:**
- All fields for the selected record, sourced from its detail endpoint.
- Any additional management actions specific to that resource type, e.g.:
  - Department: list of courses under it.
  - Course: prerequisite list with add/remove actions.
  - Student: curriculum assignment control, GPA refresh action.
  - Faculty: course assignment history, deactivate action.

**Behavior notes:** Since these actions vary per resource, check the backend for what's actually exposed on each resource's detail/action endpoints rather than assuming symmetry across resource types — not every resource has the same set of extra actions.

### 4. Curriculum Details (board layout)
**Contains:**
- Curriculum-level info at the top (name, and whatever other curriculum-level fields exist).
- One column per academic level, ordered by level number.
- Course slots displayed inside their level's column — each slot card should show enough to identify the course (name/code) and its type (required/elective).
- "Add Slot" button per level column.
- Drag-and-drop: reordering slots within a level, and moving slots between levels.
- While dragging, a trash-drop-zone appears; dropping a slot there deletes it.

**Behavior notes:**
- Moving a slot between levels is a data change (the slot's level association) — send that update to the backend when the drop completes.
- Reordering *within* a level: check whether the backend actually persists slot order (look for an order/position field on the slot model). If it doesn't, this reorder is visual-only for now — don't build a persistence call to a field that doesn't exist, and don't let the UI silently drop the user's reordering without at least a passing indication that it isn't saved, if that's the case.
- Elective slots may have a separate list of eligible courses — check whether that needs its own management UI within the slot's edit view.

---

## Phase 3 — Faculty

### 1. Dashboard
**Contains:**
- Cards/buttons for each course assigned to the authenticated faculty member.
- Selecting a course opens its Course Dashboard.

**Behavior notes:** Confirm how "assigned to this faculty member" is actually scoped by the backend (a filter param, or is it automatic based on the authenticated user) — don't fetch all courses and filter client-side if the backend already scopes it.

### 2. Course Dashboard
**Contains:**
- Module buttons/cards: Materials, Assignments, Attendance, Quizzes, each scoped to the selected course.

**Behavior notes:** This page itself likely needs no data beyond the course code/name already known from navigation — confirm whether any summary counts (e.g. "3 pending submissions") are expected here or if it's purely a navigation menu.

### 3. Management Pages (generic pattern — applies to Materials, Assignments, Quizzes; Attendance sessions follow a similar create/list pattern)
**Contains:**
- Add button, list, edit action, delete action — same generic shape as Admin's management pages.
- Selecting a record opens its Details page when there's more to show or do than the list already covers.

**Behavior notes:** Each module's create form differs meaningfully — a quiz needs nested question/choice authoring, an assignment needs file attachments, a material needs file upload, an attendance session needs a duration/expiry setting. Check the backend's expected payload shape for each before assuming a flat form works.

### 4. Details Pages
**Contains:**
- Full record detail for the selected item.
- Any extra actions specific to that module (e.g. a quiz's questions need per-question editing, not just top-level fields).

### 5. Assignment Submissions
**Contains:**
- List of student submissions for a given assignment, with enough info to identify each student and whether it's graded yet.

**Behavior notes:** Confirm whether the list includes submission status (submitted late, not yet graded, graded) so it can be shown without opening each one.

### 6. Assignment Submission Details
**Contains:**
- Full submission content/files for the selected student.
- Grading input and feedback text field, with a submit action.

**Behavior notes:** Check whether grading is a separate action from viewing (i.e., a distinct save button) and whether it's editable after first submission (re-grading).

### 7. Quiz Submissions
**Contains:**
- List of student quiz submissions, ideally showing auto-graded score where applicable so faculty can spot which ones need manual attention (essay questions).

### 8. Quiz Submission Details
**Contains:**
- Full breakdown of the student's answers per question.
- Manual grading control for essay-type questions specifically — auto-graded (multiple choice) questions shouldn't need manual input.

**Behavior notes:** Confirm how the backend distinguishes auto-graded vs manually-graded questions so the UI only shows grading inputs where they're actually needed.

### 9. Attendance Session Details
**Contains:**
- Attendance statistics summary (e.g. present/absent counts).
- List of all students expected in the session with each one's status.
- "Extend session" action.

**Behavior notes:** Confirm whether the student list includes everyone enrolled (with absent as default) or only those who actively marked attendance — this affects whether "absent" needs to be inferred client-side or comes directly from the backend.

---

## Phase 4 — Student

### 1. Dashboard
**Contains:**
- Cards for each course the student is currently enrolled in, showing available course info (name, code, and whatever else is on the enrollment/course object worth surfacing here — instructor name, schedule, etc. if present).
- Shortcut links to: Academic History, Enrollments, Study Plan, AI Academic Advisor.

**Behavior notes:** Confirm the enrollment endpoint's filtering — "currently enrolled" implies a status filter exists; don't fetch all enrollments ever made and filter client-side if the backend can scope it.

### 2. Course Dashboard
**Contains:** Same structure as Faculty's Course Dashboard — module menu (Materials, Assignments, Attendance, Quizzes) scoped to the selected course, but routing into student-facing (read/act) versions of each module rather than management versions.

### 3. Materials
**Contains:** List of all materials for the course. Selecting one opens its detail page.

### 4. Material Details
**Contains:** Full material info plus access to the attached file (download/view link).

### 5. Assignments
**Contains:** List of assignments for the course. Selecting one opens its detail page.

### 6. Assignment Details
**Contains:**
- Assignment info and any attached files.
- Submission action — the actual submission form/upload.

**Behavior notes:** Handle the case where the student has already submitted (show their existing submission / disable re-submission, or allow resubmission if the backend permits it — check deadline/resubmission rules on the backend rather than assuming).

### 7. Attendance
**Contains:**
- The student's attendance summary for the course (e.g. sessions attended vs total, percentage).
- A way to mark attendance using a session code, shown only when a session is currently active.

**Behavior notes:** Confirm how the frontend knows a session is "currently active" — either a dedicated status field/endpoint, or inferred from session start/end times; don't guess without checking.

### 8. Quizzes
**Contains:** List of quizzes for the course. Selecting one opens its detail page.

### 9. Quiz Details
**Contains:**
- Quiz info (title, description, duration, question count — whatever is exposed pre-attempt; confirm that correct answers are never included in this pre-attempt payload).
- Start/submit action for taking the quiz.

**Behavior notes:** Handle timing (duration limit) client-side if the backend doesn't enforce a hard cutoff itself — confirm which side is responsible for enforcing the time limit before building the countdown logic.

### 10. Quiz Grade
**Contains:**
- The student's result for a completed quiz.
- Displayed info should adapt to grading status — if essay questions are still pending manual grading, that should be visibly different from a fully graded, final score (don't show a final score as if final when it isn't yet).

### 11. Enrollments
**Contains:**
- List of courses available for enrollment, with backend-provided info per course (name, code, prerequisites met/not met, seats available if applicable).
- Enroll action per eligible course.

**Behavior notes:** There may be more than one "eligible courses" concept in the backend (e.g. a general list vs a curriculum-driven personalized list) — confirm which one this page should actually use, since using the wrong one could show courses the student isn't really eligible for, or hide ones they are.

### 12. Academic History
**Contains:**
- List of all courses previously taken, each showing whatever academic info is available: final grade, completion status, term/semester if present.
- Selecting a course opens its details page only if there's more info to show beyond the list row.

### 13. Study Plan
**Contains:**
- The student's curriculum rendered as a board: one column per academic level, containing that level's required and elective course slots.
- Each slot visually indicates its status: completed, active (in progress), or remaining (not yet taken) — this should come directly from the backend response, not be inferred client-side from separate enrollment data if the backend already computes it.
- Same visual layout/component as the Admin Curriculum Details board (Phase 2.4), but this student-facing version is **read-only** — no add/edit/delete/drag actions.

**Behavior notes:** Reuse the board rendering component from Phase 2.4 rather than building a second implementation — the difference here is data source (student's own curriculum) and the absence of any edit interactions.

### 14. AI Academic Advisor
**Contains:**
- Chat interface: conversation history, message input, send button.
- Responses should be grounded in the student's own academic record — confirm what context the backend automatically attaches server-side vs. what (if anything) the frontend needs to send explicitly.

### 15. AI General Chat
**Contains:**
- Same chat interface pattern as the Advisor page, but general-purpose rather than academic-record-grounded.

**Behavior notes:** These two chat pages likely share the same UI component with a different endpoint/context — build one reusable chat component rather than duplicating it.

---

## Cross-Cutting Notes for the Agent

- **Do not hardcode field lists from memory or from this document.** Every "Contains" section above describes intent; pull the actual field names, required/optional status, and nested structures from `schema.yaml` and the backend serializers/views at implementation time.
- **Role-based rendering** (Profile, Dashboards) should be driven by whatever the backend actually returns for that role, not a fixed frontend assumption of what each role "should" have.
- **Shared components**: the generic Management Page pattern (Admin + Faculty) and the Curriculum/Study Plan board (Admin + Student) should each be built once and reused, differing only in data source, available actions, and permissions.
- **Flag, don't silently patch, backend gaps** encountered during implementation (e.g. missing dashboard-module endpoint, missing slot ordering field, ambiguous eligible-courses endpoint) — these were called out during spec review and should be confirmed rather than worked around invisibly.