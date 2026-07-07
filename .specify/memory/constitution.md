<!--
Sync Impact Report
Version change: 1.1.0 -> 1.2.0
Modified principles:
- None renamed
Added sections:
- VI. Endpoint Freedom — Frontend May Use Any Backend Endpoint
- VII. JWT-Based Role Determination
Added constraints:
- Frontend may call any backend endpoint; discovered contracts must be documented
- Role MUST be read from decoded JWT claims via shared jwtUtils utility
Removed sections:
- None
Templates requiring updates:
- ✅ updated: .specify/templates/plan-template.md
- ✅ updated: .specify/templates/spec-template.md
- ✅ updated: .specify/templates/tasks-template.md
Follow-up TODOs:
- None
-->
# CampusHub Frontend Constitution

## Core Principles

### I. Frontend Boundary & API Contract First
All frontend work MUST treat `backend/schema.yaml` as the primary source of truth
for contracts, payloads, validations, and available actions. If the schema is
insufficient, implementers MAY inspect `backend/` code to resolve ambiguity, but
they MUST NOT edit backend code without explicit user permission. Backend gaps,
contract mismatches, or missing endpoints MUST be surfaced clearly instead of
being silently patched in frontend code. During frontend development, API calls
MUST target the local backend on `localhost` first unless the user explicitly
requests a different environment for the task. The frontend MUST keep the API
base URL in a single shared configuration point so switching between localhost,
staging, and production does not require scattered code edits.

Rationale: The frontend must stay aligned with the real backend contract, and the
repo explicitly separates frontend implementation from backend ownership.

### II. React Frontend Inside `frontend/`
All website UI work MUST be implemented in React and MUST live entirely inside
the `frontend/` top-level folder. The repository structure is authoritative:
`backend/` owns server behavior and `frontend/` owns the user-facing website.
Shared assumptions, generated clients, and documentation MAY reference backend
artifacts, but frontend delivery MUST NOT leak implementation into backend files
without explicit approval.

Rationale: Clear ownership keeps delivery safe, reviewable, and compatible with
the project's intended split architecture.

### III. Design-System Fidelity & RTL Readiness
Every UI surface MUST follow `DESIGN.md` as a binding design contract. Frontend
implementation MUST apply the `vercel-react-best-practices` and
`frontend-design` skills during planning, implementation, and review. All pages
MUST support runtime LTR and RTL direction using logical properties and mirrored
behavior defined in `DESIGN.md`; a component that only works in one direction is
defective and not complete.

Rationale: The project already defines a visual language and bidirectional rules;
ignoring them creates inconsistency and rework across every page.

### IV. User-Facing Data Clarity
The UI MUST display human-readable names and labels to users and MUST NOT expose
raw IDs, internal codes, or opaque backend values in visible interface content
unless the product explicitly defines them as user-facing. IDs and codes MAY be
used internally for routing, state, and API calls. Any file returned by the
backend that is meant for user viewing MUST open inside an in-page PDF viewer,
not as a raw download flow or a new browser tab by default.

Rationale: CampusHub is a user workflow product, not an admin transport layer;
visible raw identifiers and broken document flows reduce clarity and usability.

### V. End-to-End Verification Before Done
For every feature or page, implementation MUST verify the API call path first,
before building dependent UI behavior on top of it. A feature is not complete
until the page or flow is exercised end-to-end in the browser against the real
frontend behavior, including loading, success, empty, and failure states where
applicable. Issues discovered during browser verification MUST be fixed or
explicitly reported before the work is considered done. This verification
sequence MUST begin against the localhost backend configuration unless the user
has approved another environment for the task.

Rationale: This project depends on real backend integration and rich UI states;
browser-level verification is the only reliable definition of done.

### VI. Endpoint Freedom — Frontend May Use Any Backend Endpoint
The frontend MUST NOT be artificially restricted to a pre-approved subset of
backend endpoints. Any endpoint exposed by the backend MAY be called to build or
enrich a page, provided the call is authenticated where required and the
response shape is validated before rendering. When `backend/schema.yaml` does
not document an endpoint, the implementer MUST inspect backend code to confirm
the contract, document the discovered shape in the feature's `contracts/` folder,
and surface any inconsistency. The frontend MUST NOT fabricate or assume an
endpoint contract without reading the actual backend source.

Rationale: Restricting the frontend to a static subset of backend endpoints
blocks legitimate feature delivery. Discoverability of real contracts through
code inspection is always preferred over guessing or hardcoding fabricated shapes.

### VII. JWT-Based Role Determination
The frontend MUST derive the authenticated user's role exclusively from the
decoded JWT access token claims. Role-dependent UI — including page guards,
conditional navigation, permission-gated components, and admin-only controls —
MUST read role information from the JWT payload after successful authentication.
The frontend MUST NOT determine role from a separate user-profile API call
unless the JWT claims are genuinely insufficient and the implementer explicitly
documents the reason. Role values MUST NOT be hardcoded or assumed from URL
shape, component hierarchy, or any other source besides the decoded token. A
shared utility (e.g., `src/lib/jwtUtils.ts`) MUST be the single point
responsible for decoding and exposing token claims; feature code MUST consume
that utility instead of decoding the token inline.

Rationale: The backend issues role information inside the JWT at login time.
Reading role from the token eliminates an extra round-trip, ensures the UI
reflects the same authorization state the backend enforces, and centralizes
the decoding logic so role changes are handled consistently across the app.

## Implementation Constraints

- `backend/schema.yaml` MUST be checked before implementing any frontend feature.
- Backend inspection is allowed to resolve schema ambiguity AND to discover
  endpoints not yet documented in the schema. Discovered contracts MUST be
  recorded in the feature's `contracts/` folder.
- API base URL configuration MUST be centralized in one frontend-owned place
  such as an environment/config module, and feature code MUST consume that
  shared value instead of hardcoding endpoints per page or component.
- Local frontend development MUST default to the localhost API environment
  before using remote environments.
- UI work MUST reuse shared page patterns and components where the plan calls for
  common behavior, especially management pages, chat surfaces, and curriculum
  board views.
- Role-based pages MUST derive role from JWT token claims decoded via the shared
  `jwtUtils` utility. Hardcoded role values or role fetched from a secondary API
  call MUST NOT be used unless explicitly justified and documented.
- Document-viewing flows MUST prefer embedded PDF viewing as the default user
  experience.

## Delivery Workflow

1. Resolve requirements from `plan.md`, `DESIGN.md`, and `backend/schema.yaml`.
2. Identify any additional backend endpoints needed; inspect backend code to
   confirm their contracts and record discovered shapes in `contracts/`.
3. Point the frontend to the localhost API base URL through the shared
   configuration path.
4. Verify the target API call, contract shape, auth behavior, and error path.
5. Decode the JWT token via the shared `jwtUtils` utility and gate any
   role-dependent UI on the claims extracted from the token.
6. Build the React UI in `frontend/` using the established design system and RTL
   rules.
7. Validate that user-visible content is human-readable and that file responses
   open in the embedded PDF experience when applicable.
8. Open the browser and verify the feature or page end-to-end before closing the
   task.

## Governance

This constitution governs frontend planning, specification, task generation,
implementation, and review for this repository. When another document conflicts
with this constitution, this constitution takes precedence unless the user
explicitly overrides it.

Amendments MUST update this file and any affected Spec Kit templates in the same
change. Versioning follows semantic versioning for governance:
- MAJOR: Removes or redefines a core principle in a backward-incompatible way.
- MINOR: Adds a new principle or materially expands required workflow.
- PATCH: Clarifies wording without changing expected behavior.

Every plan, spec, task list, and review MUST check compliance with:
- React-only frontend delivery inside `frontend/`
- `backend/schema.yaml` as the starting contract reference; additional endpoints
  discovered via backend inspection are valid and MUST be documented
- localhost-first API usage plus centralized, easy-to-switch base URL
- `DESIGN.md` plus `vercel-react-best-practices` and `frontend-design`
- Human-readable user-facing data and embedded PDF viewing
- Role determination exclusively from decoded JWT claims via the shared `jwtUtils` utility
- API-first verification followed by browser end-to-end verification

**Version**: 1.2.0 | **Ratified**: 2026-07-05 | **Last Amended**: 2026-07-07
