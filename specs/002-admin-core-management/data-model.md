# Frontend Data Models (Deep Integration)

This document outlines the precise shape of the data managed by the Pinia entity stores for the Phase 2 Admin Core components, directly mapped from the `accounts` and `courses` Django apps.

## 1. Department
*Note: Department does NOT have an `is_active` attribute. Hard delete is used, subject to the constraint that no courses or users are assigned to it.*
- **code** (String, PK)
- **name** (String)
- **description** (String)

## 2. Faculty (User + FacultyProfile)
*Soft delete applies via User's inherited `is_active` field.*
- **college_id** (String, PK)
- **first_name** (String)
- **last_name** (String)
- **email** (String)
- **department** (String - FK to Department code)
- **is_active** (Boolean)
- **faculty_profile** (Object: `{}`) - Currently empty in the backend serializer.

## 3. Student (User + StudentProfile)
*Soft delete applies via User's inherited `is_active` field.*
- **college_id** (String, PK)
- **first_name** (String)
- **last_name** (String)
- **email** (String)
- **department** (String - FK to Department code)
- **is_active** (Boolean)
- **student_profile** (Object)
  - `join_date_year` (Integer)
  - `gpa` (Float, read-only)
  - `curriculum` (Integer - FK to Curriculum ID, nullable)

## 4. Course
*Soft delete applies via `is_active` field.*
- **course_code** (String, PK, normalized to lowercase)
- **course_name** (String)
- **description** (String)
- **credit_hours** (Integer)
- **is_active** (Boolean)
- **prerequisites** (Array of Strings - course_codes)

## 5. Curriculum Models
*Soft delete applies to `Curriculum` and `CourseSlot` via `is_active`. `CurriculumLevel` uses hard deletes.*

**Curriculum**:
- **id** (Integer, PK)
- **department** (String)
- **name** (String)
- **catalog_year** (Integer)
- **graduation_min_credits** (Integer)
- **max_credits_per_semester** (Integer)
- **max_credits_per_summer** (Integer)
- **is_active** (Boolean)

**Curriculum Level**:
- **id** (Integer, PK)
- **curriculum** (Integer)
- **level_number** (Integer)
- **min_credits** (Integer)

**Course Slot**:
- **id** (Integer, PK)
- **curriculum_level** (Integer)
- **type** (Enum: "REQUIRED", "ELECTIVE")
- **course** (String - course_code, nullable)
- **course_name** (String, read-only)
- **eligible_courses** (Array of Strings - course_codes)
- **semester** (Enum: "1", "2", "SUMMER")
- **is_active** (Boolean)

## Common State Management Pattern
All lists will be stored in Pinia using an object map indexed by ID for fast updates and lookups, alongside an array of IDs for ordered list rendering and client-side pagination.

```javascript
// Entity Store Shape
{
  items: { [id]: Entity },
  list: [id1, id2, ...],
  loading: false,
  error: null
}
```
