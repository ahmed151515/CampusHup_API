# Phase 0: Research

## Decisions

- **Routing & State**: Selected Vue Router and Pinia as directed by the root plan.
- **Styling**: Selected Vanilla CSS utilizing design tokens from `DESIGN.md` in accordance with global development guidelines (no Tailwind).
- **Authentication**: JWT parsing will be done using standard browser utilities (e.g., `jwt-decode`) to extract the role claim for route guards.
- **Folder Structure**: Code will reside exclusively in `/frontend/src` to abide by constitution rule V.
