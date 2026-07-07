# Research: Phase 1 Shared Pages

## Decision 1: Frontend foundation will be scaffolded in the existing `frontend/` directory

**Decision**: Create the React application structure inside `frontend/` because
the directory exists but does not yet contain an app scaffold.

**Rationale**: The constitution requires all UI delivery to live in `frontend/`.
The repository already separates backend ownership from frontend ownership, and
there is no existing frontend package or source tree to extend.

**Alternatives considered**:
- Build pages directly in another root directory: rejected because it violates
  the constitution.
- Delay planning until a frontend scaffold exists: rejected because the feature
  still needs a concrete implementation plan and artifacts now.

## Decision 2: Use React + TypeScript + Vite for the new frontend workspace

**Decision**: Use a TypeScript React app bootstrapped with Vite as the frontend
foundation for these pages.

**Rationale**: The repo has no established frontend runtime yet. React is
required by the constitution, TypeScript keeps contracts explicit, and Vite is
the lightest modern choice for a new React workspace in this repo shape.

**Alternatives considered**:
- JavaScript-only React: rejected because the backend contract surface is broad
  and benefits from typed client models.
- Next.js: rejected because the feature scope is an API-driven app shell, not a
  server-rendered site, and the extra framework weight is unnecessary at this
  stage.

## Decision 3: Route users by decoding the role claim from the JWT access token

**Decision**: After login returns the access token, the frontend decodes the
JWT payload client-side to read the `role` claim, then routes to the correct
role home page immediately without a follow-up network request.

**Rationale**: The backend's `RoleTokenObtainPairSerializer`
(`accounts/serializers_jwt.py`) overrides `get_token` to embed `role`,
`first_name`, and `last_name` as custom claims into every issued access
token. SimpleJWT automatically copies these claims to the access token, so the
claim is always present on a successful login. Decoding client-side is safe for
routing because the token is already verified by the backend before it is
issued, and the frontend does not trust the decoded value for authorization —
only for UX routing decisions.

**Alternatives considered**:
- Call `/api/v1/accounts/me/` after login to fetch role: rejected because it
  adds a redundant network round-trip; the role is already embedded in the
  token and reading it is instant.
- Infer role from the college ID format: rejected because it is brittle and not
  contract-driven.

## Decision 4: Password reset request UI must always show generic existence-safe messaging

**Decision**: The reset request page will always present the generic backend
success detail rather than exposing account-existence differences.

**Rationale**: Backend tests explicitly validate the same 200 response and same
generic detail string for known and unknown college IDs.

**Alternatives considered**:
- Show distinct “user not found” messaging: rejected because it conflicts with
  backend behavior and leaks account-existence information.

## Decision 5: Password reset confirmation uses URL-sourced code plus backend password validators

**Decision**: The confirmation page will read the reset code from the URL and
submit it with the new password, while surfacing backend validation failures if
the client-side checklist misses a rule.

**Rationale**: Schema evidence defines `code` and `password` as the confirmation
request body. Backend tests confirm invalid or expired codes and weak passwords
return failure responses.

**Alternatives considered**:
- Ask users to manually enter the code: rejected because the phase plan expects
  the URL to carry it and that produces a worse user experience.

## Decision 6: Chat uses a hybrid delivery model: REST for discovery/history, WebSocket for live messaging

**Decision**: Implement chat with three contract layers:
1. REST chat-group discovery.
2. REST paginated message history.
3. WebSocket live send/receive for ongoing conversation updates.

**Rationale**: Backend schema and communication code show:
- `GET /api/v1/chat/` returns the current user’s groups.
- `GET /api/v1/chat/{course_code}/messages/` returns paginated messages, newest
  first.
- `ws://<host>/ws/chat/{course_code}/?token=<JWT_ACCESS_TOKEN>` provides
  authenticated live messaging and broadcasts serialized `ChatMessage` payloads.

**Alternatives considered**:
- Poll-only chat: rejected because the backend already exposes a real-time
  channel.
- WebSocket-only chat with no REST history: rejected because the backend keeps
  discovery and history retrieval in REST.

## Decision 7: Profile rendering should be schema-driven and role-adaptive

**Decision**: Build the profile page around sections derived from the actual
returned `/accounts/me/` payload instead of hardcoding one role’s fields.

**Rationale**: Backend `me` selects different serializers for student, faculty,
and admin roles. The spec requires every returned field to be shown read-only,
including nested role-specific data.

**Alternatives considered**:
- Separate hardcoded profile pages by role: rejected because it duplicates
  rendering logic and fights the shared-page goal.

## Decision 8: Shared 403, 404, and 500 pages should be route-aware and request-aware

**Decision**: Treat unauthorized, missing, and server-failure pages as shared
system surfaces that can be shown from routing guards or request-layer failure
handling.

**Rationale**: The feature spec requires these pages to work both for unmatched
routes and for API-driven failures on direct-linked pages or protected routes.

**Alternatives considered**:
- Inline error banners only: rejected because the feature explicitly calls for
  shared recovery pages with navigation actions.

## Decision 9: Centralize API and WebSocket base URLs in one config module, defaulting to localhost

**Decision**: Use a single frontend-owned config module for REST and WebSocket
base URLs, defaulting development to localhost while allowing easy override by
environment variables.

**Rationale**: The constitution and spec both require localhost-first API usage
and easy base URL switching without scattered edits.

**Alternatives considered**:
- Hardcode per-feature endpoints: rejected because it violates the constitution.
- Default to staging/remote services: rejected because localhost-first is a
  governance rule.
