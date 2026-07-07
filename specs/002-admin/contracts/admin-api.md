# API Contracts: Phase 2 — Admin

All contracts are sourced from `backend/schema.yaml`. Auth header required on
every request: `Authorization: Bearer <access_token>`. Admin role is required
for all write operations and for admin-only read operations.

Base URL: `http://127.0.0.1:8000` (development default from `frontend/src/config/env.ts`)

---

## Departments

### List departments
```
GET /api/v1/accounts/departments/
Auth: any authenticated user
Response 200: Department[]
```

### Create department (admin only)
```
POST /api/v1/accounts/departments/
Body: { code, name, description? }
Response 201: Department
Response 400: validation error
Response 403: not admin
```

### Retrieve department
```
GET /api/v1/accounts/departments/{code}/
Response 200: Department
Response 404: not found
```

### Update department (admin only)
```
PUT  /api/v1/accounts/departments/{code}/   ← full replace
PATCH /api/v1/accounts/departments/{code}/  ← partial update
Body: PatchedDepartment (partial fields allowed on PATCH)
Response 200: Department
Response 400: validation error
Response 403: not admin
Response 404: not found
```

### Delete department (admin only)
```
DELETE /api/v1/accounts/departments/{code}/
Response 204: deleted
Response 403: not admin
Response 404: not found
```

### List department courses
```
GET /api/v1/accounts/departments/{code}/courses/
Response 200: DepartmentCourse[]
Response 404: department not found
```

---

## Faculty

### List faculty (admin only)
```
GET /api/v1/accounts/faculty/
Response 200: Faculty[]
```

### Create faculty (admin only)
```
POST /api/v1/accounts/faculty/
Body: { college_id, first_name, last_name, email, department? }
Response 201: Faculty
Response 400: validation error
Response 403: not admin
```

### Retrieve / Update / Delete faculty (admin only)
```
GET    /api/v1/accounts/faculty/{college_id}/   → Faculty
PUT    /api/v1/accounts/faculty/{college_id}/   → Faculty (full replace)
PATCH  /api/v1/accounts/faculty/{college_id}/   → Faculty (partial)
DELETE /api/v1/accounts/faculty/{college_id}/   → 204
```

---

## Students

### List students (admin only)
```
GET /api/v1/accounts/students/
Response 200: Student[]
```

### Create student (admin only)
```
POST /api/v1/accounts/students/
Body: { college_id, first_name, last_name, email, department?, student_profile: { join_date_year, curriculum? } }
Response 201: Student
```

### Retrieve / Update / Delete student (admin only)
```
GET    /api/v1/accounts/students/{college_id}/
PUT    /api/v1/accounts/students/{college_id}/
PATCH  /api/v1/accounts/students/{college_id}/
DELETE /api/v1/accounts/students/{college_id}/
```

### Assign curriculum (admin only)
```
POST /api/v1/accounts/students/{college_id}/assign-curriculum/
Body: (verify exact payload from schema — curriculum id expected)
Response 200: updated Student
Response 404: student not found
```

### Refresh GPA (admin only)
```
POST /api/v1/accounts/students/{college_id}/refresh-gpa/
Response 200: (confirm response shape)
Response 404: student not found
```

---

## Courses

### List / Create courses (admin for write)
```
GET  /api/v1/courses/
POST /api/v1/courses/
Body (create): { course_code, course_name, description?, credit_hours, is_active? }
Response 200 / 201: Course
```

### Retrieve / Update / Delete course (admin for write)
```
GET    /api/v1/courses/{course_code}/
PUT    /api/v1/courses/{course_code}/
PATCH  /api/v1/courses/{course_code}/
DELETE /api/v1/courses/{course_code}/
```

### Prerequisite management (admin only)
```
GET  /api/v1/courses/{course_code}/prerequisites/        → list
POST /api/v1/courses/{course_code}/add-prerequisite/     → add one
POST /api/v1/courses/{course_code}/remove-prerequisite/  → remove one
(verify exact body shape for add/remove from schema)
```

---

## Course-Faculty Assignments

### List assignments for a course (admin only)
```
GET /api/v1/courses/{course_course_code}/faculty/
Response 200: CourseFaculty[]
```

### Create assignment (admin only)
```
POST /api/v1/courses/{course_course_code}/faculty/
Body: { faculty, academic_year, semester, is_active? }
Response 201: CourseFaculty
Response 400: already assigned or validation error
Response 404: course not found
```

### Retrieve / Update / Delete assignment (admin only)
```
GET    /api/v1/courses/{course_course_code}/faculty/{id}/
PUT    /api/v1/courses/{course_course_code}/faculty/{id}/
PATCH  /api/v1/courses/{course_course_code}/faculty/{id}/
DELETE /api/v1/courses/{course_course_code}/faculty/{id}/
```

### Deactivate assignment (admin only)
```
PATCH /api/v1/courses/{course_course_code}/faculty/{id}/deactivate/
Response 200: CourseFaculty (with is_active: false)
Response 404: assignment not found
```

---

## Curriculum

### List / Create curricula (admin only)
```
GET  /api/v1/courses/curriculum/
POST /api/v1/courses/curriculum/
Body (create): { department, name, catalog_year, graduation_min_credits,
                 max_credits_per_semester, max_credits_per_summer, is_active? }
Response 200 / 201: Curriculum
```

### Retrieve / Update / Delete curriculum (admin only)
```
GET    /api/v1/courses/curriculum/{id}/
PUT    /api/v1/courses/curriculum/{id}/
PATCH  /api/v1/courses/curriculum/{id}/
DELETE /api/v1/courses/curriculum/{id}/
```

---

## Curriculum Levels

### List / Create levels (admin only)
```
GET  /api/v1/courses/curriculum/{curriculum_pk}/levels/
POST /api/v1/courses/curriculum/{curriculum_pk}/levels/
Body: { curriculum, level_number, min_credits }
Response 200 / 201: CurriculumLevel
```

### Retrieve / Update / Delete level (admin only)
```
GET    /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
PUT    /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
PATCH  /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
DELETE /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
```

---

## Course Slots

### List / Create slots within a level (admin only)
```
GET  /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/
POST /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/
Body: { curriculum_level, type, course?, semester, is_active? }
Response 200 / 201: CourseSlot
```

### Retrieve / Update / Delete slot (admin only)
```
GET    /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
PUT    /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
PATCH  /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
DELETE /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
```

**Move slot to different level** (drag-and-drop drop handler):
```
PATCH /api/v1/courses/curriculum/{curriculum_pk}/levels/{source_level_pk}/slots/{id}/
Body: { curriculum_level: <target_level_id> }
Response 200: CourseSlot (with updated curriculum_level)
```

### Eligible-course management (elective slots only, admin only)
```
POST   /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/
Body: AddEligibleCourseRequest (course code)
Response 201: (verify response shape)

DELETE /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/{course_code}/
Response 204: removed
```

---

## Error Response Shape (standard)

All error responses follow the Django REST Framework default:
```json
{
  "detail": "Human-readable error message"
}
```
or field-level validation errors:
```json
{
  "field_name": ["Error message 1", "Error message 2"]
}
```
The frontend must surface these messages to the admin user as-is, not replace them
with generic text (per FR-009 and the constitution's backend-gap surfacing rule).
