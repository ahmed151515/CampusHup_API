# Quickstart: Phase 1 Shared Pages

## Goal

Validate the shared frontend pages end to end against the local backend before
moving on to later phases.

## Prerequisites

- Backend dependencies installed
- Backend database and seed data available
- Local backend API running
- Frontend workspace scaffolded in `frontend/`
- Frontend environment configured to default to localhost API and localhost
  WebSocket hosts

## Backend Run

From the repo root:

```powershell
cd backend
.venv\Scripts\python.exe manage.py runserver
```

Expected outcome:
- Backend serves the API and WebSocket endpoints locally
- `backend/schema.yaml` remains the contract source for implementation

## Frontend Run

From the repo root after scaffolding:

```powershell
cd frontend
npm install
npm run dev
```

Expected outcome:
- Frontend runs locally
- Shared API config points to localhost by default without code edits in page
  files

## Validation Scenarios

### 1. Login and role routing

1. Open the login page.
2. Submit valid credentials.
3. Confirm tokens are stored through the chosen auth layer.
4. Confirm the app calls `/api/v1/accounts/me/`.
5. Confirm the user is routed to the correct role home page.

Expected outcome:
- Valid users reach the correct role destination.
- Invalid users see the backend-returned login failure message.

### 2. Password reset request

1. Open the reset request page.
2. Submit a known college ID.
3. Submit an unknown college ID.

Expected outcome:
- Both attempts show the same existence-safe generic response behavior.

### 3. Password reset confirmation

1. Open the confirmation page with a valid reset code in the URL.
2. Submit mismatched passwords.
3. Submit a weak password.
4. Submit a valid strong password.
5. Repeat with an expired or invalid code.

Expected outcome:
- Client-side mismatch is blocked before request.
- Backend password rule failures surface clearly.
- Valid reset succeeds.
- Invalid or expired codes return clear recovery guidance.

### 4. Chat groups and conversation

1. Sign in as a user with chat memberships.
2. Open the chat groups page.
3. Enter one conversation.
4. Confirm history loads from `GET /api/v1/chat/{course_code}/messages/`.
5. Confirm live connection opens to `WS /ws/chat/{course_code}/`.
6. Send a message.

Expected outcome:
- Group list shows course names/codes.
- Empty-state users see a dedicated empty view.
- Conversation distinguishes own messages from others.
- Live messages appear without page refresh.

### 5. Profile rendering

1. Open the profile page as student, faculty, and admin users.

Expected outcome:
- Each role sees all returned fields rendered read-only.
- Nested role-specific data is grouped cleanly.
- No raw internal IDs appear as primary visible labels unless intentionally
  user-facing.

### 6. Shared error pages

1. Force a forbidden route or request.
2. Open a missing route or deleted resource URL.
3. Simulate or stub a 5xx page-load failure.

Expected outcome:
- 403 shows shared unauthorized page.
- 404 shows shared not found page.
- 5xx shows shared server error page with retry behavior.

## Related Artifacts

- [plan.md](C:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/specs/001-shared-pages/plan.md)
- [research.md](C:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/specs/001-shared-pages/research.md)
- [data-model.md](C:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/specs/001-shared-pages/data-model.md)
- [shared-pages-api.md](C:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/specs/001-shared-pages/contracts/shared-pages-api.md)
