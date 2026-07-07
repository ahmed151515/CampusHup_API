# Quickstart: Phase 2 — Admin

## Prerequisites

1. Backend running on `http://127.0.0.1:8000` (Django dev server).
2. Frontend dev server running (`npm run dev` inside `frontend/`).
3. An admin user account exists in the database (college ID pattern: `ADMIN01`).
4. At least one department, faculty member, student, and course exist for
   meaningful list validation.

---

## 1. Admin Login & Dashboard

**Scenario**: Sign in as admin and reach the dashboard.

1. Navigate to `http://localhost:5173/login`.
2. Enter admin credentials and submit.
3. **Expected**: Redirected to `/admin` (or the admin home route). Dashboard
   displays module cards for Departments, Faculty, Students, Courses, and
   Curriculum.
4. Click each module card.
5. **Expected**: Each click navigates to the corresponding management page without
   error.

**If dashboard module list is hardcoded**: Confirm the component or page includes a
visible development notice that the module list is static, not dynamically loaded
from the backend.

---

## 2. Department CRUD

**Scenario**: Create, view, edit, and delete a department.

```
API verification first:
GET /api/v1/accounts/departments/         → 200 with list
POST /api/v1/accounts/departments/        → 201 { code: "TST", name: "Test Dept" }
GET /api/v1/accounts/departments/TST/     → 200 department object
PATCH /api/v1/accounts/departments/TST/  → 200 updated name
DELETE /api/v1/accounts/departments/TST/ → 204
```

Browser validation:
1. Open `/admin/departments`.
2. Click Add → fill form → submit. Record appears in list.
3. Click Edit on the new record → change name → submit. List updates.
4. Click Delete → confirm → record removed from list.
5. Navigate to the department detail page. Verify that the courses belonging
   to that department are listed (calls `/departments/{code}/courses/`).

---

## 3. Faculty CRUD + Assignment History

**Scenario**: Create a faculty member, assign them to a course, view their detail.

```
POST /api/v1/accounts/faculty/            → 201
POST /api/v1/courses/{course_code}/faculty/  → 201 (assign DR001 to CS301)
GET  /api/v1/courses/{course_code}/faculty/  → 200 with assignment list
PATCH /api/v1/courses/{course_code}/faculty/{id}/deactivate/ → 200 (is_active: false)
```

Browser validation:
1. Create a faculty member via Add form.
2. Open the Faculty detail page. Verify assignment history is visible.
3. Click Deactivate on an active assignment. Verify the assignment reflects
   deactivated status.
4. Delete the faculty member via the management list. Confirm deletion or verify
   the backend error if blocked by related records.

---

## 4. Student CRUD + Curriculum Assignment + GPA Refresh

**Scenario**: Create a student, assign a curriculum, trigger GPA refresh.

```
POST /api/v1/accounts/students/                        → 201
POST /api/v1/accounts/students/{college_id}/assign-curriculum/  → 200
POST /api/v1/accounts/students/{college_id}/refresh-gpa/       → 200
```

Browser validation:
1. Create a student via Add form. Verify they appear in the list.
2. Open the Student detail page. Use the curriculum assignment control to assign
   a curriculum. Verify the student's profile reflects the new curriculum.
3. Click GPA Refresh. Verify visible feedback (success state or updated GPA value).

---

## 5. Course CRUD + Prerequisite Management

**Scenario**: Create a course, add and remove prerequisites.

```
POST /api/v1/courses/                             → 201
GET  /api/v1/courses/{course_code}/prerequisites/ → 200 []
POST /api/v1/courses/{course_code}/add-prerequisite/    → 200
POST /api/v1/courses/{course_code}/remove-prerequisite/ → 200
```

Browser validation:
1. Create a course via Add form. Verify it appears in the list.
2. Open the Course detail page. Add a prerequisite course. Verify it appears
   in the prerequisite list.
3. Remove the prerequisite. Verify it disappears from the list.
4. Attempt to delete a course with active enrollments. Verify the backend error
   message is surfaced rather than a generic failure.

---

## 6. Course-Faculty Assignment Management

**Scenario**: Assign and deactivate a faculty-course teaching relationship.

```
GET  /api/v1/courses/{course_course_code}/faculty/       → 200 list
POST /api/v1/courses/{course_course_code}/faculty/       → 201
PATCH /api/v1/courses/{course_course_code}/faculty/{id}/deactivate/ → 200
DELETE /api/v1/courses/{course_course_code}/faculty/{id}/ → 204
```

Browser validation:
1. Open the course-faculty management page for a given course.
2. Create an assignment. Verify it appears in the list.
3. Deactivate the assignment. Verify its status updates.
4. Delete the assignment. Verify it is removed.

---

## 7. Curriculum Board

**Scenario**: View, add, move, and delete curriculum slots.

```
GET  /api/v1/courses/curriculum/                                 → 200 list
GET  /api/v1/courses/curriculum/{id}/                            → 200 Curriculum
GET  /api/v1/courses/curriculum/{id}/levels/                     → 200 CurriculumLevel[]
GET  /api/v1/courses/curriculum/{id}/levels/{level_pk}/slots/    → 200 CourseSlot[]
POST /api/v1/courses/curriculum/{id}/levels/{level_pk}/slots/    → 201
PATCH .../slots/{slot_id}/  { curriculum_level: <other_level_id> } → 200 (move)
DELETE .../slots/{slot_id}/                                      → 204
```

Browser validation:
1. Open the curriculum board for an existing curriculum. Verify columns render
   in level_number order with slots inside.
2. Click "Add Slot" in a level column. Create a slot. Verify it appears in
   that column.
3. Drag the slot to a different level column. On drop:
   - Verify the slot moves visually to the target column.
   - Verify the PATCH request is sent with the new `curriculum_level` value.
   - Verify the backend confirms the change (slot stays in the new column on
     page reload).
4. Drag a slot within its current column:
   - Verify the visual reorder works.
   - Verify **no** backend request is sent (no order field on slot).
   - Verify the UI shows a notice that the order is not saved.
5. Drag a slot to the trash zone. Confirm the deletion dialog. Verify the slot
   is deleted (DELETE request sent, slot disappears on reload).
6. Open an elective slot for editing. Verify the eligible-course manager is
   shown. Add and remove a course from the eligible list. Verify each change
   is reflected.

---

## Error State Validation

- Submit any Add form with missing required fields. **Expected**: field-level
  validation errors from the backend are displayed next to the relevant fields,
  not as a generic toast.
- Attempt to delete a record while unauthenticated. **Expected**: Redirected
  to login.
- Navigate to `/admin/departments` as a faculty or student user. **Expected**:
  Redirected to `/403` by the admin route guard.
