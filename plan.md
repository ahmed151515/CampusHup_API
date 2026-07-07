# CampusHub — Frontend Implementation Plan

## Project Description
CampusHub is a university management platform with three roles — Admin, Faculty, and Student — covering authentication, curriculum and course management, faculty instruction and grading, attendance, quizzes/assignments, enrollment, messaging, and academic history. The frontend is being rebuilt in **Vue**, using UI screens exported from Google Stitch (40 static HTML/Tailwind screens) as the visual reference, against an **existing backend** whose real endpoints are defined in the repo's `backend_endpoint` file. The Stitch export's own `DESIGN.md` is not used — the project's design tokens come from a separate design tool and will already exist as `DESIGN.md` at the repo root when this plan is executed.

Project-wide ground rules (naming, endpoint/design-token source of truth, page-connectivity requirement, and how the Stitch export is treated) live in the project constitution and apply to every phase below.

---

## Phase 1 — Foundation: Shell, Routing Skeleton, Auth, System States
This is the phase every later phase depends on. Nothing here is optional or deferrable.

**Build:**
- Vue app scaffold, router configuration, state management setup.
- Full route table for all real pages (post-dedup), each registered with a stub component per the constitution's routing rule.
- Shared `SideNavBar` (role-branded: Admin Panel / Faculty Portal / Student Portal) and `TopNavBar` (search, notifications, profile), built as finished reusable Vue components — every later phase depends on these.
- Design tokens wired in from repo-root `DESIGN.md`.
- Fully built (not stubbed) pages in this phase: Login, Reset Password, Reset Password Confirmation, Unauthorized (403 — single version), Not Found (404), Server Error (500).
- Auth endpoints wired from `backend_endpoint` (login, password reset, password reset confirm).

**Exit condition:** app runs, every page is reachable via nav/routing, unfinished pages are visibly marked per the constitution, auth flow works end-to-end.

---

## Phase 2 — Admin: Core Management
**Build:** Admin Dashboard, Manage Students, Manage Faculty, Manage Departments, Manage Courses, Curriculum Board.

**Depends on:** Phase 1 shell/nav/auth. Admin role routing must already resolve correctly to these stubs before work starts.

**Endpoints:** pulled from `backend_endpoint` for accounts/students, accounts/faculty, accounts/departments, courses, and curriculum — confirm exact paths against the repo file rather than assuming they match the earlier Stitch documentation.

---

## Phase 3 — Admin: Assignments, Faculty Mapping & Submission Oversight
**Build:** Manage Assignments, Course-Faculty Assignments, Grade Submission (admin-side), Assignment Submissions (list/tracking view).

**Depends on:** Phase 2's course and faculty data structures — assignment-to-course and faculty-to-course relationships need Phase 2's course/faculty CRUD to exist first, even just as working API-backed screens.

---

## Phase 4 — Faculty: Dashboards & Instruction
**Build:** Faculty Dashboard, Course Dashboard (Faculty — `_v2` version only), Manage Course Materials, Manage Quizzes, Edit Quiz Questions.

**Depends on:** Phase 1 role-routing for Faculty Portal nav, Phase 2's course data (a faculty course dashboard needs real courses to exist).

---

## Phase 5 — Faculty: Attendance & Grading
**Build:** Manage Attendance (session creation), Attendance Sheet, Attendance Session Details, Quiz Submissions Tracking, Quiz Submission Details/Grading.

**Depends on:** Phase 4's quiz management (can't track/grade quiz submissions before quizzes exist) and course structure from Phase 2.

---

## Phase 6 — Student: Dashboards & Enrollment
**Build:** Student Dashboard, Course Dashboard (Student), Course Enrollment, Academic History.

**Depends on:** Phase 2's course catalog (enrollment needs real courses to browse/register into) and Phase 1's role-routing for Student Portal nav.

---

## Phase 7 — Student: Coursework, Attendance & Planning
**Build:** Assignment Submission (upload), Quiz in Progress (taking UI), Mark Attendance (student self-check-in), My Study Plan.

**Depends on:** Phase 4's assignments/quizzes (nothing to submit against otherwise), Phase 5's attendance session codes (student check-in needs a real session created by faculty first), Phase 6's enrollment (study plan and course-specific submission only make sense for enrolled students).

---

## Phase 8 — Shared: Messaging & Profile
**Build:** Chat Groups, Chat Conversation, Profile.

**Depends on:** every role's data existing (chat groups are course-based, profile shows academic records) — built last since it's the one area that pulls context from all three roles at once, and by this point the underlying course/enrollment/faculty data actually exists to populate it meaningfully.

---

## What I still need from you before Phase 1 can be specified precisely
1. The repo (or at minimum the `backend_endpoint` file) — I haven't seen it yet, only the three Stitch zips are uploaded so far. Endpoints referenced above are placeholders pending that file.
2. The final Stitch zip once you've finished fixing it, so Phase 1's route list matches exactly (no leftover duplicates, corrected naming).
3. Confirmation on Vue specifics if you have preferences already decided — Vue Router + Pinia is the default assumption for Phase 1's scaffold unless you want something else specified.