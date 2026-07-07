# Shared Pages API Contract

## Scope

This contract maps the Phase 1 shared pages to the existing backend interfaces
that the frontend must consume. `backend/schema.yaml` remains the source of
truth; this file is an implementation-facing summary for planning and tasking.

## Endpoint Map

| Page / Flow | Interface | Purpose | Notes |
|---|---|---|---|
| Login | `POST /api/v1/accounts/auth/login/` | Authenticate with `college_id` and `password` | Returns JWT tokens; `role`, `first_name`, and `last_name` are embedded as claims in the access token — decode client-side for routing |
| Silent refresh | `POST /api/v1/accounts/auth/refresh/` | Renew access token in background | Must be hidden from user unless renewal fails |
| Logout/session clear | `POST /api/v1/accounts/auth/logout/` | Invalidate refresh token | Used when implementing explicit sign-out later or forced expiry cleanup |
| Current user profile | `GET /api/v1/accounts/me/` | Get role-aware user payload | Returns student/faculty/admin serializer shape |
| Password reset request | `POST /api/v1/accounts/auth/password-reset/` | Start reset flow with `college_id` | Response is intentionally generic |
| Password reset confirm | `POST /api/v1/accounts/auth/password-reset/confirm/` | Complete reset with `code` and `password` | Invalid/expired code and weak passwords return errors |
| Chat groups | `GET /api/v1/chat/` | List groups for current user | Ordered by course code in backend view |
| Chat history | `GET /api/v1/chat/{course_code}/messages/` | List paginated course messages | Backend returns newest first, page size 50 |
| Live chat | `WS /ws/chat/{course_code}/?token=<access>` | Receive and send real-time chat messages | Payload send format is `{ "content": "..." }` |

## Shared Response Shapes

### Login response

- Contains at least:
  - `access` (JWT access token; payload includes `role`, `first_name`, `last_name` claims)
  - `refresh`
- Decode the access token payload client-side (base64 split on the second segment) to
  read `role` for immediate home-page routing. No follow-up request needed for routing.

### Password reset request response

- Uses:
  - `detail`
- Current backend behavior is existence-safe generic messaging for both known
  and unknown college IDs.

### Password reset confirm request

- Request body:
  - `code`
  - `password`

### Chat group item

- Fields:
  - `id`
  - `course_code`
  - `course_name`

### Chat message item

- Fields:
  - `id`
  - `content`
  - `sender.college_id`
  - `sender.full_name`
  - `created_at`

### Generic message response

- Some backend responses use:
  - `message`
- Error/detail responses may instead use:
  - `detail`
- Frontend request handling should normalize these for user display.

## WebSocket Contract

### Connect

- URL:
  - `ws://<host>/ws/chat/{course_code}/?token=<JWT_ACCESS_TOKEN>`
- Admission rules:
  - user must be authenticated
  - chat group must exist
  - user must be a member

### Send

```json
{
  "content": "Hello world"
}
```

### Receive

- Server broadcast format is a serialized `ChatMessage` object.

### WebSocket failure signals

- Close code `4001`: unauthenticated
- Close code `4004`: group not found
- Close code `4003`: not a member
- Inline socket error payloads may include:
  - `error`

## Error Handling Contract

| Situation | Expected frontend behavior |
|---|---|
| `401` during protected requests | attempt session recovery if refresh is possible; otherwise return to unauthenticated state |
| `403` | show shared unauthorized page or protected-route denial state |
| `404` | show shared not found page for the current route/resource |
| `5xx` | show shared server error page with retry action |
| Chat socket connection rejection | show conversation-specific failure state and preserve back navigation |

## Integration Notes

- Chat history arrives newest first from REST, so the frontend should normalize
  ordering for the reading experience it chooses.
- Role-aware routing decodes the JWT access token payload client-side to read
  the `role` claim immediately after login. No follow-up `/accounts/me/` call
  is needed for routing.
- Profile rendering should treat nested role-profile objects as display sections,
  not raw JSON blobs.
- All REST and WebSocket hosts must come from the same centralized environment
  config family, with localhost defaults for development.
