# Data Model: Phase 2 — Admin

All entity shapes below are derived directly from `backend/schema.yaml`.
Field names, types, and read-only status match the schema exactly. No fields
are assumed or inferred.

---

## Department

**Source**: `Department` schema / `/api/v1/accounts/departments/`

| Field         | Type    | Required | Read-only | Notes                              |
|---------------|---------|----------|-----------|------------------------------------|
| `code`        | string  | ✓        |           | Unique department code (e.g. `CS`); URL path key |
| `name`        | string  | ✓        |           | Human-readable department name     |
| `description` | string  |          |           | Optional description text          |

**Relationships**:
- Has many **Courses** — accessible via `GET /api/v1/accounts/departments/{code}/courses/` returning `DepartmentCourse` objects.

---

## Faculty

**Source**: `Faculty` schema / `/api/v1/accounts/faculty/`

| Field        | Type   | Required | Read-only | Notes                           |
|--------------|--------|----------|-----------|---------------------------------|
| `college_id` | string | ✓        |           | Faculty identifier (e.g. `DR001`); URL path key |
| `department` | string |          |           | Department code string (FK reference) |
| `first_name` | string | ✓        |           |                                 |
| `last_name`  | string | ✓        |           |                                 |
| `email`      | string | ✓        |           | Validated email format          |

**Relationships**:
- Has many **CourseFaculty** assignment records — accessible via
  `GET /api/v1/courses/{course_code}/faculty/` filtered per faculty.
  The Faculty detail page lists all assignments belonging to this faculty member
  by querying assignments per their `college_id`.

---

## Student

**Source**: `Student` schema / `/api/v1/accounts/students/`

| Field            | Type           | Required | Read-only | Notes                           |
|------------------|----------------|----------|-----------|---------------------------------|
| `college_id`     | string         | ✓        |           | Student identifier (e.g. `202603001`); URL path key |
| `department`     | string         |          |           | Department code string          |
| `first_name`     | string         | ✓        |           |                                 |
| `last_name`      | string         | ✓        |           |                                 |
| `email`          | string         | ✓        |           | Validated email format          |
| `student_profile`| StudentProfile | ✓        |           | Nested profile block (see below)|

### StudentProfile (nested in Student)

| Field            | Type    | Required | Read-only | Notes                           |
|------------------|---------|----------|-----------|---------------------------------|
| `join_date_year` | integer | ✓        |           | Calendar year of enrollment     |
| `gpa`            | decimal |          | ✓         | GPA on a 4.0 scale (read-only)  |
| `curriculum`     | integer |          |           | FK to Curriculum id; nullable   |

**Actions** (admin-only):
- `POST /api/v1/accounts/students/{college_id}/assign-curriculum/` — assigns a curriculum
- `POST /api/v1/accounts/students/{college_id}/refresh-gpa/` — triggers GPA recalculation

---

## Course

**Source**: `Course` schema / `/api/v1/courses/`

| Field          | Type     | Required | Read-only | Notes                              |
|----------------|----------|----------|-----------|------------------------------------|
| `course_code`  | string   | ✓        |           | Unique course code (e.g. `CS301`); URL path key |
| `course_name`  | string   | ✓        |           | Human-readable name                |
| `description`  | string   |          |           |                                    |
| `credit_hours` | integer  | ✓        |           | Min 0                              |
| `is_active`    | boolean  |          |           | Defaults to true                   |
| `created_at`   | datetime |          | ✓         |                                    |
| `updated_at`   | datetime |          | ✓         |                                    |
| `created_by`   | string   |          | ✓         | College ID of creator              |
| `prerequisites`| string[] |          | ✓         | Array of prerequisite course codes |

**Actions** (admin-only):
- `POST /api/v1/courses/{course_code}/add-prerequisite/` — adds a prerequisite
- `GET  /api/v1/courses/{course_code}/prerequisites/` — lists prerequisites
- `POST /api/v1/courses/{course_code}/remove-prerequisite/` — removes a prerequisite

---

## CourseFaculty (Course-Faculty Assignment)

**Source**: `CourseFaculty` schema / `/api/v1/courses/{course_course_code}/faculty/`

| Field           | Type    | Required | Read-only | Notes                              |
|-----------------|---------|----------|-----------|------------------------------------|
| `id`            | integer |          | ✓         | Assignment record ID               |
| `faculty`       | string  | ✓        |           | Faculty `college_id` (write)       |
| `faculty_name`  | string  |          | ✓         | Resolved full name (read-only)     |
| `course`        | string  |          | ✓         | Course code (read-only, from URL)  |
| `academic_year` | string  | ✓        |           | e.g. `2025-2026` (max 9 chars)     |
| `semester`      | SemesterEnum | ✓   |           | From `SemesterEnum`                |
| `is_active`     | boolean |          |           | Defaults assumed true on create    |

**Actions** (admin-only):
- `PATCH /api/v1/courses/{course_code}/faculty/{id}/deactivate/` — deactivates this assignment

---

## Curriculum

**Source**: `Curriculum` schema / `/api/v1/courses/curriculum/`

| Field                     | Type    | Required | Read-only | Notes                        |
|---------------------------|---------|----------|-----------|------------------------------|
| `id`                      | integer |          | ✓         |                              |
| `department`              | string  | ✓        |           | Department code string       |
| `name`                    | string  | ✓        |           | Max 255 chars                |
| `catalog_year`            | integer | ✓        |           | Min 0                        |
| `graduation_min_credits`  | integer | ✓        |           | Min 0                        |
| `max_credits_per_semester`| integer | ✓        |           | Min 0                        |
| `max_credits_per_summer`  | integer | ✓        |           | Min 0                        |
| `is_active`               | boolean |          |           |                              |

**Relationships**:
- Has many **CurriculumLevels** via `/api/v1/courses/curriculum/{curriculum_pk}/levels/`

---

## CurriculumLevel

**Source**: `CurriculumLevel` schema / `/api/v1/courses/curriculum/{curriculum_pk}/levels/`

| Field          | Type    | Required | Read-only | Notes           |
|----------------|---------|----------|-----------|-----------------|
| `id`           | integer |          | ✓         |                 |
| `curriculum`   | integer | ✓        |           | FK to Curriculum|
| `level_number` | integer | ✓        |           | Min 0; ordering key for board columns |
| `min_credits`  | integer | ✓        |           | Min 0           |

**Relationships**:
- Has many **CourseSlots** via `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/`

---

## CourseSlot

**Source**: `CourseSlot` schema / `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/`

| Field              | Type     | Required | Read-only | Notes                                  |
|--------------------|----------|----------|-----------|----------------------------------------|
| `id`               | integer  |          | ✓         |                                        |
| `curriculum_level` | integer  | ✓        |           | FK to CurriculumLevel; **updated to move slot between levels** |
| `type`             | TypeEnum | ✓        |           | `REQUIRED` or `ELECTIVE`              |
| `course`           | string   |          |           | Course code; nullable                  |
| `course_name`      | string   |          | ✓         | Resolved name (read-only)              |
| `eligible_courses` | string[] |          |           | Array of eligible course codes (elective slots) |
| `semester`         | SemesterEnum | ✓   |           |                                        |
| `is_active`        | boolean  |          |           |                                        |

> ⚠️ **No order/position field exists on CourseSlot.** Within-level slot
> reordering via drag-and-drop is visual-only and is not persisted.

**Eligible-course management** (elective slots only):
- `POST   .../slots/{id}/eligible-courses/` with `AddEligibleCourseRequest` — adds a course
- `DELETE .../slots/{id}/eligible-courses/{course_code}/` — removes a course

---

## State Transitions

### CourseFaculty Assignment
```
created (is_active: true) ──PATCH /deactivate──► deactivated (is_active: false)
```

### CourseSlot Level
```
slot.curriculum_level = <level_A> ──PATCH curriculum_level = <level_B>──► slot.curriculum_level = <level_B>
```
