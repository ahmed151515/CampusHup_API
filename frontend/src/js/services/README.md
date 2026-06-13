# Campus Hub — localStorage services (API-ready)

These modules simulate backend CRUD with `localStorage`. When connecting a real API:

1. Replace method bodies in `users-service.js`, `quizzes-service.js`, etc. with `fetch()` calls.
2. Keep return shapes (`{ ok, user, errors }`) stable so UI modules do not change.
3. Swap `CampusStorage` for an HTTP client that returns the same JSON shapes.

## Default admin (first run)

| Field    | Value        |
|----------|--------------|
| Username | `admin`      |
| Password | `admin12345` |
| Role     | admin        |

## Storage keys

See `storage-keys.js` for the canonical list.
