# Quickstart Validation Guide: Phase 3 — Admin: Assignments, Faculty Mapping

**Date**: 2026-07-10 | **Feature**: `specs/004-admin-assignments-faculty`

## Prerequisites

- Backend running at `http://127.0.0.1:8000/` (Django dev server)
- Frontend running at `http://localhost:5173/` (`npm run dev`)
- An Admin user account exists with a valid JWT accessible from the login page
- At least one Course and one Faculty member exist in the system (created in Phase 2)

---

## Scenario 1: Manage Course-Faculty Assignments (FR-001, FR-002)

**Validates**: Listing, creating, and deactivating course-faculty assignments.

### Setup
```bash
# Confirm at least one course and one faculty exist via backend
curl -X GET http://127.0.0.1:8000/api/v1/courses/ -H "Authorization: Bearer <admin_token>"
curl -X GET http://127.0.0.1:8000/api/v1/accounts/faculty/ -H "Authorization: Bearer <admin_token>"
```

### Validation Steps
1. Log in as Admin → navigate to `/admin/courses`
2. Select any course → navigate to its **Faculty Assignments** tab → URL should be `/admin/courses/{courseCode}/faculty`
3. **Expected**: Faculty assignment list renders. If empty, a "No faculty assigned" state is shown.
4. Click **Assign Faculty** → select a faculty member from the dropdown → submit.
5. **Expected**: New faculty assignment appears in the list. Backend call is `POST /api/v1/courses/{courseCode}/faculty/`.
6. Click **Deactivate** on the assignment.
7. **Expected**: Assignment disappears from the active list. Backend call is `PATCH /api/v1/courses/{courseCode}/faculty/{id}/deactivate/` (NOT DELETE).

---

## Scenario 2: Manage Course Assignments (FR-003)

**Validates**: Full CRUD for assignments on a course.

### Validation Steps
1. Navigate to `/admin/courses/{courseCode}/assignments`
2. **Expected**: Assignment list loads from `GET /{courseCode}/assignments/`
3. Click **Create Assignment** → fill title, description, due date → submit.
4. **Expected**: New assignment appears in the list.
5. Click **Edit** on an assignment → change the title → save.
6. **Expected**: Assignment title updates. Backend call is `PATCH /{courseCode}/assignments/{id}/`
7. Click **Delete** on an assignment → confirm the dialog.
8. **Expected**: Assignment is removed. Backend call is `DELETE /{courseCode}/assignments/{id}/`

---

## Scenario 3: View Assignment Submissions — Read-Only (FR-004, FR-005)

**Validates**: Admin can view submissions but cannot grade them.

### Validation Steps
1. Navigate to `/admin/courses/{courseCode}/assignments/{assignmentId}/submissions`
2. **Expected**: Submissions table loads from `GET /{courseCode}/assignments/{assignmentId}/submissions/`
3. **Expected**: Each row shows student name, submission date, and grade (or "Ungraded").
4. **Expected**: There is NO grade input, edit button, or grading action available anywhere on this page.
5. Open browser DevTools → Network tab — confirm no `PATCH .../grade/` calls are made.

---

## Scenario 4: Role Guard (FR-006)

**Validates**: Non-admin users cannot access the new routes.

### Validation Steps
1. Log in as Faculty or Student.
2. Manually navigate to `/admin/courses/{courseCode}/faculty`.
3. **Expected**: Redirected to `/403` Unauthorized page immediately.

---

## Endpoint Reference

| Feature | Method | Endpoint |
|---|---|---|
| List course faculty | GET | `/api/v1/courses/{courseCode}/faculty/` |
| Assign faculty | POST | `/api/v1/courses/{courseCode}/faculty/` |
| Deactivate faculty assignment | PATCH | `/api/v1/courses/{courseCode}/faculty/{id}/deactivate/` |
| List assignments | GET | `/api/v1/{courseCode}/assignments/` |
| Create assignment | POST | `/api/v1/{courseCode}/assignments/` |
| Update assignment | PATCH | `/api/v1/{courseCode}/assignments/{id}/` |
| Delete assignment | DELETE | `/api/v1/{courseCode}/assignments/{id}/` |
| List submissions (read-only) | GET | `/api/v1/{courseCode}/assignments/{assignmentId}/submissions/` |
