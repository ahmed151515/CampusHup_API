# Tasks: Phase 1 Shared Pages

**Input**: Design documents from `/specs/001-shared-pages/`

**Prerequisites**: plan.md ✅, spec.md ✅, data-model.md ✅, contracts/shared-pages-api.md ✅, quickstart.md ✅

**Tests**: No test tasks generated (not requested in spec or by user).

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

---

> [!IMPORTANT]
> ## Mandatory Pre-Implementation Reading (for the agent executing `/speckit-implement`)
>
> **Before executing any task in this file, the implementing agent MUST read and internalize the following skills:**
>
> 1. **`/vercel-react-best-practices`** — skill file at:
>    `c:\Users\ahmed\Desktop\Projects\CampusHup_API\CampusHup_API\.agents\skills\vercel-react-best-practices\SKILL.md`
>    Read this for: React performance patterns, component patterns, data-fetching strategy, bundle optimization, and Next.js/Vite best practices to apply throughout all component and hook implementations.
>
> 2. **`/frontend-design`** — skill file at:
>    `C:\Users\ahmed\.gemini\config\skills\frontend-design\SKILL.md`
>    Read this for: Visual design direction, typography decisions, color palette choices, spacing systems, animation guidance, and aesthetic principles to apply to every page and component.
>
> **These skills govern every UI task in this file. An agent that skips them will produce
> mediocre, generic-looking code. Read them first, then begin with T001.**

---

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths are included in every task description

## Path Conventions

All source files live under `frontend/` at the repository root.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Scaffold the React app and establish the shared foundation that
every user story depends on.

**⚠️ CRITICAL**: Complete every task in this phase before starting Phase 2.

- [x] T001 Scaffold the React + TypeScript + Vite app in `frontend/` using `npm create vite@latest . -- --template react-ts` from inside the `frontend/` directory; confirm `frontend/package.json` exists and the dev server starts
- [x] T002 Install runtime dependencies: `react-router-dom`, `axios`, `react-hook-form`, `zod`, `@hookform/resolvers` — run `npm install` inside `frontend/`
- [x] T003 [P] Add dev dependencies: `vitest`, `@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`, `jsdom` — run `npm install -D` inside `frontend/`
- [x] T004 [P] Configure path aliases in `frontend/vite.config.ts` — add `resolve.alias` mapping `@` to `frontend/src` so imports use `@/` prefix throughout the codebase
- [x] T005 [P] Configure TypeScript paths in `frontend/tsconfig.json` — add `compilerOptions.paths` entry `"@/*": ["./src/*"]` matching the Vite alias
- [x] T006 Create the planned folder structure inside `frontend/src/`: `app/router/`, `app/providers/`, `app/layout/`, `config/`, `features/auth/`, `features/chat/`, `features/profile/`, `features/system-pages/`, `components/`, `lib/`, `styles/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core shared infrastructure that MUST be complete before ANY user
story page can be implemented.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T007 Create `frontend/src/config/env.ts` — export `API_BASE_URL` defaulting to `http://127.0.0.1:8000` and `WS_BASE_URL` defaulting to `ws://127.0.0.1:8000`; read values from `import.meta.env.VITE_API_BASE_URL` and `import.meta.env.VITE_WS_BASE_URL` when present
- [x] T008 Create `frontend/src/lib/apiClient.ts` — build an Axios instance using `API_BASE_URL` from `@/config/env`; attach the JWT access token from storage on every request via a request interceptor; use a response interceptor to attempt a silent token refresh (`POST /api/v1/accounts/auth/refresh/`) on `401` responses and retry the original request once; on second failure clear the session and redirect to `/login`
- [x] T009 Create `frontend/src/lib/authStorage.ts` — export typed helpers `saveTokens(access, refresh)`, `getAccessToken()`, `getRefreshToken()`, `clearTokens()` that read/write to `localStorage` under consistent key names
- [x] T010 Create `frontend/src/lib/tokenUtils.ts` — export `decodeTokenPayload(token: string): Record<string, unknown>` that base64-decodes the middle segment of the JWT (split on `.`) and JSON-parses it; export `getRoleFromToken(token: string): string | undefined` that calls `decodeTokenPayload` and returns the `role` claim; use these in `AuthProvider` to extract `role`, `first_name`, and `last_name` immediately from the access token without a follow-up network request
- [x] T011 Create `frontend/src/app/providers/AuthProvider.tsx` — define an `AuthContext` holding `{ user, sessionStatus, login, logout }` where `sessionStatus` follows the states in `data-model.md` (anonymous → authenticating → authenticated → refreshing → expired); on mount decode the stored access token with `getRoleFromToken()` to rehydrate `user.role` and set `sessionStatus` to `authenticated` (if a valid token exists) or `expired` (if refresh fails); export `useAuth()` hook
- [x] T012 Create `frontend/src/app/router/ProtectedRoute.tsx` — a route wrapper that reads `sessionStatus` from `useAuth()`; redirects to `/login` when `anonymous` or `expired`; shows a loading indicator while `authenticating` or `refreshing`; renders `<Outlet />` when `authenticated`
- [x] T013 Create `frontend/src/app/router/index.tsx` — define all routes using `createBrowserRouter`: `/login`, `/password-reset`, `/password-reset/confirm`, and inside a `<ProtectedRoute>` wrapper: `/chat`, `/chat/:courseCode`, `/profile`; also register `*` catch-all pointing to the shared 404 page; register `/403`, `/404`, and `/500` routes
- [x] T014 Create `frontend/src/main.tsx` — render `<AuthProvider>` wrapping `<RouterProvider router={router}>` into `document.getElementById('root')`
- [x] T015 [P] Create `frontend/src/styles/global.css` — apply the design principles from the `/frontend-design` skill: import a distinctive Google Font (e.g. Inter or Outfit), define CSS custom properties for a curated color palette (avoid plain primary colors — use HSL-tuned shades), spacing scale, border radii, and font stack; set `body { font-family: var(--font-sans); }` and `html { direction: ltr; }` with a data attribute hook (`[dir="rtl"]`) for RTL support per `DESIGN.md`; add base micro-animation variables (`--transition-fast`, `--transition-base`) for use across components
- [x] T016 [P] Create `frontend/src/components/LoadingSpinner.tsx` — a reusable centered spinner component used while async data loads; accepts optional `label` prop for accessibility; styled with the project's animation variables

**Checkpoint**: Foundation ready — all user story phases can now start.

---

## Phase 3: User Story 1 — Access Shared Entry Pages (Priority: P1) 🎯 MVP

**Goal**: Users can sign in, request a password reset, and complete a password
reset from shared authentication entry points.

**Independent Test**: Open `/login` with valid credentials → confirms role-based
redirect. Open `/login` with invalid credentials → confirms backend error message.
Open `/password-reset` → submit any college ID → confirms generic outcome message.
Open `/password-reset/confirm?code=VALID` → submit matching valid passwords →
confirms success. Repeat with expired code → confirms recovery guidance.

### Implementation for User Story 1

- [x] T017 [P] [US1] Create `frontend/src/features/auth/types.ts` — define and export TypeScript interfaces: `LoginRequest { college_id: string; password: string }`, `LoginResponse { access: string; refresh: string }`, `MeResponse { college_id: string; first_name: string; last_name: string; email: string; role: string; role_profile: unknown }`, `PasswordResetRequestPayload { college_id: string }`, `PasswordResetConfirmPayload { code: string; password: string }`, `DecodedTokenPayload { role: string; first_name: string; last_name: string; [key: string]: unknown }`
- [x] T018 [P] [US1] Create `frontend/src/features/auth/authApi.ts` — export async functions using the Axios instance from `@/lib/apiClient`: `loginUser(payload: LoginRequest): Promise<LoginResponse>` calling `POST /api/v1/accounts/auth/login/`; `fetchCurrentUser(): Promise<MeResponse>` calling `GET /api/v1/accounts/me/`; `requestPasswordReset(payload): Promise<{ detail: string }>` calling `POST /api/v1/accounts/auth/password-reset/`; `confirmPasswordReset(payload): Promise<{ detail: string }>` calling `POST /api/v1/accounts/auth/password-reset/confirm/`
- [x] T019 [US1] Create `frontend/src/features/auth/LoginPage.tsx` — render a login form using React Hook Form + Zod schema (`college_id` required, `password` required); apply premium design from the `/frontend-design` skill (no generic form styling — use the project's color palette, spacing tokens, and micro-animations on interaction states); include a password visibility toggle; on submit call `login()` from `AuthProvider` which calls `loginUser()` → `saveTokens()` → decodes JWT claims via `getRoleFromToken()` to set `user.role` immediately; navigate to the role-correct home via `getRoleHomePath(user.role)` inside a `useEffect` that fires when `sessionStatus === 'authenticated'`; on failure display the `detail` or `message` field returned by the backend verbatim; wire to route `/login`
- [x] T020 [US1] Create `frontend/src/features/auth/PasswordResetRequestPage.tsx` — render a form with a single `college_id` field validated by Zod (required, non-empty); on submit call `requestPasswordReset()`; display the `detail` response message from the backend verbatim regardless of whether the college ID exists (existence-safe behavior); on API error show the returned detail; wire to route `/password-reset`
- [x] T021 [US1] Create `frontend/src/features/auth/PasswordResetConfirmPage.tsx` — read `code` query parameter from the URL on mount (show an error and link back to `/password-reset` if missing or empty); render a form with `password` and `confirm_password` fields; display password requirement hints below the field (minimum 8 characters, not too similar to personal information, not a commonly used password, not entirely numeric per FR-006); validate client-side that both fields match before submission; on mismatch show inline error without calling the API; on submit call `confirmPasswordReset({ code, password })`; on success show a success banner and a link to `/login`; on 4xx error display the backend `detail` or field-level errors and offer a link back to `/password-reset`; wire to route `/password-reset/confirm`
- [x] T022 [US1] Update `AuthProvider` in `frontend/src/app/providers/AuthProvider.tsx` — implement the `login(college_id, password)` action: call `loginUser()` → `saveTokens()` → call `getRoleFromToken(access)` to extract `role`, `first_name`, `last_name` from the JWT claims immediately → set `user` with decoded claims and `sessionStatus = 'authenticated'`; implement `logout()`: call `clearTokens()` and reset state to `anonymous`; the `/accounts/me/` endpoint is NOT called during login — it is only called when the profile page needs the full `role_profile` payload

**Checkpoint**: User Story 1 fully functional — sign-in, password reset request,
and password reset confirmation all work end-to-end against the localhost backend.

---

## Phase 4: User Story 2 — Shared Communication and Identity Pages (Priority: P2)

**Goal**: Authenticated users can view their chat group list, read and send
messages in a course conversation, and view their read-only profile.

**Independent Test**: Sign in as a user with chat memberships → open `/chat` →
see group list with course names. Enter a conversation → see history, sender
names, timestamps. Send a message → it appears distinguished from others. Open
as a user with no memberships → see empty state. Open `/profile` as student,
faculty, and admin → see all returned fields rendered read-only with no raw IDs
as primary labels.

### Implementation for User Story 2

- [x] T023 [P] [US2] Create `frontend/src/features/chat/types.ts` — define and export: `ChatGroup { id: number | string; course_code: string; course_name: string }`, `ChatMessage { id: number | string; content: string; sender: { college_id: string; full_name: string }; created_at: string }`, `ConversationFeedView { messages: ChatMessage[]; is_loading_history: boolean; is_connecting_live: boolean; has_more_history: boolean; send_status: 'idle' | 'sending' | 'error'; connection_error: string | null }`
- [x] T024 [P] [US2] Create `frontend/src/features/profile/types.ts` — define and export: `ProfileSectionItem { label: string; value: string }`, `ProfileSection { section_title: string; items: ProfileSectionItem[] }`, and a helper type `RawProfilePayload` as `Record<string, unknown>` to represent the unknown role-specific shape returned by `/accounts/me/`
- [x] T025 [P] [US2] Create `frontend/src/features/chat/chatApi.ts` — export async functions: `fetchChatGroups(): Promise<ChatGroup[]>` calling `GET /api/v1/chat/`; `fetchChatHistory(courseCode: string): Promise<ChatMessage[]>` calling `GET /api/v1/chat/{courseCode}/messages/` (handle pagination — collect first page, results arrive newest-first so reverse for display order)
- [x] T026 [P] [US2] Create `frontend/src/features/profile/profileUtils.ts` — export `buildProfileSections(payload: RawProfilePayload): ProfileSection[]`; iterate the top-level keys of the payload; scalar values (`string | number | boolean`) become `{ label: humanize(key), value: String(value) }` items in a "Basic Info" section; nested objects become their own section named after the key with their own `{ label, value }` items; skip null/undefined values; never expose raw backend key names as primary labels (use a humanize helper that converts snake_case to Title Case)
- [x] T027 [US2] Create `frontend/src/features/chat/ChatGroupsPage.tsx` — on mount call `fetchChatGroups()`; while loading show `<LoadingSpinner label="Loading chats…" />`; on success render a list of chat group cards each showing `course_name` and `course_code` and navigating to `/chat/:courseCode` on click; apply card design per the `/frontend-design` skill (hover elevation, smooth transition); when the list is empty render an explicit empty state with a heading and descriptive message (no blank list); on fetch error render an inline error message; wire to route `/chat`
- [x] T028 [US2] Create `frontend/src/features/chat/useChatConversation.ts` — a custom hook that accepts `courseCode: string`; on mount loads REST history via `fetchChatHistory(courseCode)` (reverse to chronological order) into `messages`; opens a native WebSocket to `WS_BASE_URL + /ws/chat/{courseCode}/?token=ACCESS_TOKEN`; on `message` event appends the parsed `ChatMessage` to `messages`; on socket close with code `4001/4003/4004` sets `connection_error` to a human-readable string; exposes `sendMessage(content: string)` that sends `JSON.stringify({ content })` over the socket and sets `send_status` appropriately; cleans up socket on unmount; returns `ConversationFeedView`
- [x] T029 [US2] Create `frontend/src/features/chat/ChatConversationPage.tsx` — reads `:courseCode` param; uses `useChatConversation(courseCode)`; shows course code/name in a page header; while `is_loading_history` shows `<LoadingSpinner />`; renders message list where each bubble shows `sender.full_name`, formatted `created_at`, and `content`; visually distinguishes messages sent by `useAuth().user.college_id` from others (right-aligned own messages, left-aligned others — apply the chat bubble aesthetic from the `/frontend-design` skill); shows an empty state when history is empty and live connection is open; shows `connection_error` banner when socket fails; includes a message input field + send button that calls `sendMessage()`; wire to route `/chat/:courseCode`
- [x] T030 [US2] Create `frontend/src/features/profile/ProfilePage.tsx` — on mount call `GET /api/v1/accounts/me/` (reuse `fetchCurrentUser()` from `authApi.ts`); while loading show `<LoadingSpinner />`; on success pass the full response payload to `buildProfileSections()` and render each `ProfileSection` as a labeled card with `{ label, value }` rows; show all returned fields including nested `role_profile` data; never render raw backend field names as primary visible text; wire to route `/profile`

**Checkpoint**: User Story 2 fully functional — chat groups, live conversation,
and profile all work independently of User Story 3.

---

## Phase 5: User Story 3 — Recover Gracefully From Shared Error States (Priority: P3)

**Goal**: Users land on consistent, actionable shared error pages for
unauthorized access (403), missing resources (404), and unexpected failures (500).

**Independent Test**: Navigate to `/403` directly → see unauthorized page with
back and home actions. Navigate to any unknown route → see 404 page with home
action. Navigate to `/500` → see server error page with retry and home actions.
Simulate a 5xx API error during page load in ChatGroupsPage → confirm the 500
page or inline error surfaces correctly.

### Implementation for User Story 3

- [x] T031 [P] [US3] Create `frontend/src/features/system-pages/UnauthorizedPage.tsx` — render a full-page layout with a title ("Access Denied"), a short explanation ("You don't have permission to view this page."), a "Go Back" button (`window.history.back()`), and a "Go Home" button that routes to the role-appropriate home determined from `useAuth().user?.role`; apply the design aesthetic from the `/frontend-design` skill (not a plain red error page); wire to route `/403`
- [x] T032 [P] [US3] Create `frontend/src/features/system-pages/NotFoundPage.tsx` — render a full-page layout with a title ("Page Not Found"), a short explanation ("The page you're looking for doesn't exist or has been moved."), and a "Go Home" button routing to the role-appropriate home; wire to the `*` catch-all route and to the explicit `/404` route in the router
- [x] T033 [P] [US3] Create `frontend/src/features/system-pages/ServerErrorPage.tsx` — accept optional `onRetry?: () => void` prop; render a title ("Something Went Wrong"), a short explanation, a "Retry" button (calls `onRetry()` if provided, else `window.location.reload()`), and a "Go Home" button routing to the role-appropriate home; wire to route `/500`
- [x] T034 [US3] Create `frontend/src/lib/errorHandler.ts` — export `resolveErrorRoute(status: number): string` that returns `'/403'` for 403, `'/404'` for 404, and `'/500'` for 5xx; export `getErrorDetail(error: unknown): string` that safely extracts the `detail` or `message` field from an Axios error response or falls back to a generic string
- [x] T035 [US3] Update the Axios response interceptor in `frontend/src/lib/apiClient.ts` — after handling `401` with silent refresh, for `403` navigate to `/403`, for `404` navigate to `/404`, and for `5xx` navigate to `/500` using the router's navigate function (import `router` from `@/app/router`); guard the 401 interceptor so it skips `clearTokens()` + redirect logic when the failing request URL contains `/auth/login/`
- [x] T036 [US3] Update `frontend/src/features/chat/ChatGroupsPage.tsx` and `frontend/src/features/chat/ChatConversationPage.tsx` — wrap the async data-load in try/catch; on a 5xx error pass `onRetry` that re-triggers the fetch to a locally rendered `<ServerErrorPage onRetry={…} />` instead of navigating away, preserving back navigation; confirm loading, empty, and failure states are all visually distinct

**Checkpoint**: All three error states are independently reachable and testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that cut across all user stories and prepare the
feature for browser validation per `quickstart.md`.

- [x] T037 [P] Add RTL support per `DESIGN.md` in `frontend/src/styles/global.css` — replace any directional CSS properties (`margin-left`, `padding-right`, `text-align: left`, etc.) with logical equivalents (`margin-inline-start`, `padding-inline-end`, `text-align: start`); test by setting `<html dir="rtl">` in the browser
- [x] T038 [P] Create `frontend/src/components/RoleHome.tsx` — export a helper `getRoleHomePath(role: string | undefined): string` that maps `'student'` and `'faculty'` to `'/chat'` and `'admin'` to `'/'` (or the known admin home); import and use this in `UnauthorizedPage`, `NotFoundPage`, `ServerErrorPage`, and `LoginPage` to remove duplicated role-routing logic
- [x] T039 [P] Add `frontend/.env.example` with `VITE_API_BASE_URL=http://127.0.0.1:8000` and `VITE_WS_BASE_URL=ws://127.0.0.1:8000` so any developer can copy it to `.env.local` without hunting for the variable names
- [x] T040 Run the full `quickstart.md` validation sequence against the local backend: start the backend (`cd backend && .venv\Scripts\python.exe manage.py runserver`), start the frontend (`cd frontend && npm run dev`), then step through all six validation scenarios (login + role routing via JWT token decode, password reset request, password reset confirm, chat groups + conversation, profile rendering for each role, all three shared error pages); record any failures and fix before marking this task complete

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 — **blocks all user stories**
- **Phase 3 (US1 — P1)**: Depends on Phase 2 — MVP scope, deliver first
- **Phase 4 (US2 — P2)**: Depends on Phase 2 — can start in parallel with Phase 3 once Phase 2 is done
- **Phase 5 (US3 — P3)**: Depends on Phase 2 — T035/T036 depend on pages from US1/US2 existing
- **Phase 6 (Polish)**: Depends on all Phase 3–5 tasks being complete

### User Story Dependencies

- **US1 (P1)**: After Phase 2 — no dependency on US2 or US3
- **US2 (P2)**: After Phase 2 — no dependency on US1 or US3 (uses `useAuth()` from Foundational phase)
- **US3 (P3)**: After Phase 2 — T035/T036 reference pages created in US1/US2 so complete those first in practice

### Within Each User Story

- Types → API functions → Custom hooks/utils → Page components
- Pages wire to routes after their component file exists
- Browser verification is required before marking a story complete

### Parallel Opportunities

- T003–T005 (Phase 1) can all run in parallel
- T007–T010 independent; T011 depends on T009+T010; T012/T013 depend on T011; T014 depends on T013; T015/T016 independent
- T017–T018 (US1 types + API) run in parallel before T019–T022
- T023–T026 (US2 types + API + utils) all run in parallel before T027–T030
- T031–T033 (US3 error pages) all run in parallel before T034–T036
- T037–T039 (Phase 6) all run in parallel before T040

---

## Parallel Example: User Story 2

```
# Run in parallel (different files, no dependencies):
T023  frontend/src/features/chat/types.ts
T024  frontend/src/features/profile/types.ts
T025  frontend/src/features/chat/chatApi.ts
T026  frontend/src/features/profile/profileUtils.ts

# Then run in parallel:
T027  frontend/src/features/chat/ChatGroupsPage.tsx
T028  frontend/src/features/chat/useChatConversation.ts  <- needed by T029
T030  frontend/src/features/profile/ProfilePage.tsx

# Then (T029 depends on T028):
T029  frontend/src/features/chat/ChatConversationPage.tsx
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Read `/vercel-react-best-practices` and `/frontend-design` skills (mandatory)
2. Complete Phase 1: Setup (T001–T006)
3. Complete Phase 2: Foundational (T007–T016) — CRITICAL, blocks everything
4. Complete Phase 3: User Story 1 (T017–T022)
5. **STOP and VALIDATE**: Run quickstart.md scenarios 1–3 (login, reset request, reset confirm)
6. Demo / review before continuing to US2

### Incremental Delivery

1. Phase 1 + Phase 2 → Foundation ready
2. Phase 3 (US1) → Auth entry flow complete → validate → Demo (MVP)
3. Phase 4 (US2) → Chat + profile complete → validate → Demo
4. Phase 5 (US3) → Error pages complete → validate → Demo
5. Phase 6 → Polish + full quickstart validation → Feature complete

---

## Notes

- Every task includes an exact file path — no guessing required
- [P] tasks touch different files and have no incomplete dependencies; run them together
- [Story] label maps each task to its user story for traceability
- **Role routing**: decode `role` from the JWT access token using `getRoleFromToken()` (see T010); the login endpoint embeds `role`, `first_name`, `last_name` as JWT claims via `RoleTokenObtainPairSerializer` — no follow-up `/accounts/me/` call needed for routing
- `/accounts/me/` is only called on the profile page (T030) to get the full `role_profile` shape
- Chat history from REST arrives newest-first; reverse to chronological order before rendering
- WebSocket URL pattern: `WS_BASE_URL + /ws/chat/{courseCode}/?token=ACCESS_TOKEN`
- Normalize `detail` vs `message` field from backend responses in `getErrorDetail()`
- Use logical CSS properties (`inline-start/end`, `block-start/end`) everywhere for RTL compliance
- Apply `/frontend-design` principles to every page and component — no plain/generic UI
- Apply `/vercel-react-best-practices` patterns in every hook and component
- Verify browser end-to-end before marking any story complete
- Commit after completing each phase or logical group of tasks
