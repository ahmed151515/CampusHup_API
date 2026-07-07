# Implementation Plan: Phase 1 Shared Pages

**Branch**: `[001-shared-pages]` | **Date**: 2026-07-06 | **Spec**: [spec.md](C:/Users/ahmed/Desktop/Projects/CampusHup_API/CampusHup_API/specs/001-shared-pages/spec.md)

**Input**: Feature specification from `/specs/001-shared-pages/spec.md`

## Summary

Build the shared frontend entry and system pages in `frontend/` as a React web
app foundation: login, password reset request, password reset confirmation,
chat groups, chat conversation, profile, and shared 403/404/500 pages. The
plan uses the backend schema as the source of truth, defaults API traffic to
localhost through a centralized base URL config, uses JWT auth with silent
refresh, and combines REST plus WebSocket delivery for course chat.

## Technical Context

**Language/Version**: TypeScript 5.x on Node.js 20.x for the frontend workspace

**Primary Dependencies**: React 18+, React Router, Vite, Axios or fetch wrapper,
React Hook Form, Zod, Vitest, Testing Library

**Storage**: Browser storage for auth session material; backend remains the
system of record

**Testing**: Vitest + Testing Library for component/integration tests; browser
validation against the live backend on localhost

**Target Platform**: Responsive web application in modern desktop and mobile
browsers

**Project Type**: React web application in `frontend/` consuming an existing
backend API and WebSocket surface

**Performance Goals**: Match spec outcomes for login, reset, chat access, and
profile visibility; first usable shared pages should feel immediate under normal
campus-network conditions

**Constraints**: Frontend-only changes, localhost-first API usage, centralized
base URL configuration, RTL support, human-readable data rendering, API check
before UI work, browser end-to-end verification before completion

**Scale/Scope**: 9 shared pages across three user roles, one shared auth
session flow, one shared REST/WebSocket chat flow, one shared error-state
pattern

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Pass. All planned work lives in `frontend/` and assumes React delivery.
- Pass. Backend contract usage remains explicit and bounded to schema-plus-ambiguity
  inspection.
- Pass. `accounts/serializers_jwt.py` confirmed that `RoleTokenObtainPairSerializer`
  embeds `role`, `first_name`, and `last_name` as JWT claims. Role routing
  reads these claims directly from the decoded token; no follow-up `/api/v1/accounts/me/`
  call is needed post-login.
- Pass. Plan uses a single frontend config source for the API base URL with
  localhost as the default development target.
- Pass. Plan follows `DESIGN.md` with runtime RTL/LTR support, logical
  properties, balanced headings, mirrored directional icons, and shared tokens.
- Pass. User-visible fields will favor `course_name`, `course_code`, sender
  `full_name`, and role-specific display labels over raw identifiers.
- Pass. No Phase 1 page requires document viewing, but the shared app shell will
  reserve an in-page PDF viewer pattern for later phases instead of raw download
  behavior.
- Pass. Workflow includes contract verification first, then UI implementation,
  then browser end-to-end validation on localhost.

## Project Structure

### Documentation (this feature)

```text
specs/001-shared-pages/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── shared-pages-api.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
├── accounts/
├── communication/
├── config/
├── tests/
└── schema.yaml

frontend/
└── [currently empty; Phase 1 will establish the React app structure]

specs/
└── 001-shared-pages/
```

### Planned Frontend Structure

```text
frontend/
├── package.json
├── src/
│   ├── app/
│   │   ├── router/
│   │   ├── providers/
│   │   └── layout/
│   ├── config/
│   ├── features/
│   │   ├── auth/
│   │   ├── chat/
│   │   ├── profile/
│   │   └── system-pages/
│   ├── components/
│   ├── lib/
│   ├── styles/
│   └── main.tsx
└── tests/
```

**Structure Decision**: Use the existing split repo shape with the Django API in
`backend/` and create the React app in the currently empty `frontend/`
directory. Shared pages will be grouped by feature area, with app-level routing,
providers, and config separated from page-specific logic.

## Phase 0: Research

- Confirm login token claims. **Resolved**: `accounts/serializers_jwt.py`
  shows `RoleTokenObtainPairSerializer` embeds `role`, `first_name`, and
  `last_name` as custom JWT claims. Role routing decodes the access token
  client-side immediately after login — no follow-up `/api/v1/accounts/me/`
  call is required for routing.
- Confirm password reset behavior. Current evidence shows password reset request
  is intentionally generic for both known and unknown college IDs.
- Confirm password reset confirmation contract. Current evidence shows the reset
  code comes from URL context on the frontend and is submitted as `code` plus
  `password`.
- Confirm chat delivery model. Current evidence shows REST discovery plus
  paginated REST history and a WebSocket channel for live send/receive.
- Confirm frontend bootstrap strategy. Current repo evidence shows `frontend/`
  exists but is not scaffolded yet.

## Phase 1: Design & Contracts

- Create the frontend app shell, shared config, auth provider, API client, and
  routing foundation.
- Define page-to-endpoint mappings and error-handling contracts for the shared
  pages.
- Model auth session, profile variants, chat groups/messages, and shared system
  error states.
- Define quickstart validation for localhost backend plus frontend development
  flow.
- Update agent context so future work points to this feature plan.

## Post-Design Constitution Check

- Frontend-only React delivery remains intact.
- Backend contract usage remains explicit and bounded to schema-plus-ambiguity
  inspection.
- Localhost-first API configuration remains a design requirement, not an
  implementation afterthought.
- Shared pages will use the design tokens and logical properties from the first
  scaffolded layout and form components.
- Human-readable rendering is accounted for in profile, chat group, chat
  message, and shared error-page design.
- API-first validation and browser verification are both represented in the
  quickstart flow.

## Complexity Tracking

No constitution violations require justification.
