# Frontend Data Models: Phase 3 — Admin: Assignments, Faculty Mapping

**Date**: 2026-07-10 | **Feature**: `specs/004-admin-assignments-faculty`

*Extends [Phase 2 data-model.md](../../002-admin-core-management/data-model.md)*

---

## 1. CourseFaculty

Represents the link between a Faculty member and a Course. Fetched from `/courses/{course_course_code}/faculty/`.

- **id** (Integer, PK)
- **course** (String — course_code FK)
- **faculty** (String — faculty college_id FK)
- **faculty_name** (String, read-only — denormalized display name)
- **is_active** (Boolean — soft-delete flag; deactivation via `PATCH .../deactivate/`)

> **Soft-delete rule**: When removing a faculty-course link, PATCH to `/deactivate/` sets `is_active = false`. Never call DELETE.

---

## 2. Assignment

Represents a coursework task for students in a course. Fetched from `/{course_code}/assignments/`.

- **id** (Integer, PK)
- **course** (String — course_code FK, inferred from URL)
- **title** (String)
- **description** (String)
- **due_date** (ISO 8601 DateTime string)

> **Delete rule**: Assignments use standard DELETE (no soft-delete endpoint exists). The backend does not expose an `is_active` or `/deactivate/` sub-action for assignments.

---

## 3. Submission (Read-Only for Admin)

Represents a student's response to an Assignment. Fetched from `/{course_code}/assignments/{assignment_pk}/submissions/`.

- **id** (Integer, PK)
- **assignment** (Integer — FK)
- **student** (String — college_id, read-only)
- **student_name** (String, read-only — denormalized display name)
- **submitted_at** (ISO 8601 DateTime string, read-only)
- **file** (URL string — link to uploaded submission file)
- **grade** (Float or null — set by Faculty via grade endpoint, read-only in Admin UI)
- **feedback** (String or null — set by Faculty, read-only in Admin UI)

> **Admin access rule**: The Admin UI must never render grade-edit controls for submissions. The `PATCH .../grade/` endpoint is intentionally unused from Admin pages.

---

## Pinia Store Shape: `assignmentStore.ts`

```typescript
// State shape for the assignmentStore
interface AssignmentStoreState {
  // Course-Faculty Assignments (keyed by CourseFaculty ID)
  courseFaculty: {
    items: Record<number, CourseFaculty>
    list: number[]
    loading: boolean
    error: string | null
    currentCourseCode: string | null
  }

  // Assignments (keyed by Assignment ID)
  assignments: {
    items: Record<number, Assignment>
    list: number[]
    loading: boolean
    error: string | null
    currentCourseCode: string | null
  }

  // Submissions — on-demand only, not persistently cached
  submissions: {
    items: Submission[]
    loading: boolean
    error: string | null
    currentAssignmentId: number | null
  }
}
```

## Relationship Summary

```
Course (from Phase 2)
  └── CourseFaculty  (1:M — one course has many faculty assignments)
        └── Faculty  (from Phase 2 accounts)
  └── Assignment  (1:M — one course has many assignments)
        └── Submission  (1:M — one assignment has many submissions)
              └── Student (from Phase 2 accounts)
```
