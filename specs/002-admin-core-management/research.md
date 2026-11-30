# Research & Technical Decisions

## Form Interaction UX
- **Decision**: Use Modal dialogs for all create and edit operations (Departments, Students, Faculty, Courses).
- **Rationale**: Keeps the Admin user in the context of the list view, as clarified in the specification.
- **Alternatives considered**: Dedicated separate pages/routes (rejected for simpler context-switching) and inline row editing (rejected for complexity of larger forms).

## List View Data Fetching
- **Decision**: Implement client-side pagination for Admin list views.
- **Rationale**: Best suited for moderate data sizes where all records can be fetched at once, allowing fast sorting and filtering on the client without repeated backend calls.
- **Alternatives considered**: Server-side pagination and infinite scroll.

## Department Deletion Constraints
- **Decision**: Prevent the deletion of a Department if it still has associated Faculty or Courses, displaying a clear validation error message.
- **Rationale**: Avoids cascading deletions or orphaning critical academic entities.
- **Alternatives considered**: Cascade soft-delete or orphaning.

## Entity Deletion Strategy
- **Decision**: Use Soft Deletes (PATCH `is_active=False`) for active models (Student, Faculty, Course, Curriculum, CourseSlot) instead of HTTP DELETE. For models WITHOUT an `is_active` field (Department, CurriculumLevel), use standard HTTP DELETE (hard delete), subject to server-side constraints.
- **Rationale**: Mandated by the CampusHub Constitution (Principle XIII) which states: "Any model that has an `active` attribute must not be hard-deleted...". The actual backend field is `is_active`. Departments and Levels lack this field and thus rely on the native delete.
- **Alternatives considered**: Blanket HTTP DELETE (prohibited for active models) or adding `is_active` to Department (out of scope for frontend tasks).
