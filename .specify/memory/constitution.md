<!-- Sync Impact Report
- Version change: 1.5.0 → 1.6.0
- Modified principles: None
- Added sections: Principle XV (API Client Generation & Hooks)
- Removed sections: None
- Templates requiring updates: ✅ AGENTS.md rules synchronized
- Follow-up TODOs: None
-->

# CampusHub Frontend Constitution

## Core Principles

### I. Source of Truth & Design Tokens
The Stitch export is an initial idea and a visual/structural reference only. The real `backend_endpoints.md` file and the `DESIGN.md` in the repo root are the actual sources of truth. Design tokens MUST be pulled from the repo-root `DESIGN.md`, never from Stitch's bundled design doc.

### II. Unwired Functionality & Removing Fallbacks
Any page or interactive element that isn't yet connected to a real backend endpoint MUST show a clear, visible indicator to the user (e.g., a "not yet available" badge/disabled state) rather than silently failing or looking finished. **Furthermore, every phase MUST remove any mock data or fallback logic if it conflicts with the phase's ability to see and use the real data.**

### III. No Forward Gaps
Phase 1 builds the complete route skeleton — every page exists as a routed stub behind the shared shell/nav from day one. Later phases fill in a stub's real content; they NEVER introduce a page or route that didn't already exist as a link target.

### IV. Role Determination
The user's role (Admin / Faculty / Student) MUST be read from the JWT token — never from local state, a URL param, or a manual toggle. Route guards and role-based nav/UI all derive from the token's claims.

### V. Code Location
All frontend code lives in the `frontend` folder of the repo. Nothing frontend-related is placed at the repo root or mixed into backend folders.

### VI. Endpoint Discovery and Usage
Endpoint usage is flexible, not phase-locked to a fixed list. The frontend can use any available endpoint to build a page. **Crucially, the LLM MUST fully load and read the `backend_endpoints_index.md` file to discover available endpoints before assuming an endpoint does not exist.** The LLM should use the index to locate the relevant routes, and then consult `backend_endpoints.md` for specific payload details.

### VII. Mandatory Skill Read
Any LLM running `/speckit.implement` MUST read the `frontend-design` skill first, before writing any UI code — this applies to every phase, every time, not just once at project start.

### VIII. Verification Before Completion
The LLM MUST verify its work — routes resolve, the page renders, the intended endpoint is actually called and handled — before reporting a phase or task as finished. A task is not "done" because the code was written; it's done once it's been checked to actually work. **The LLM MUST test the output and verify the behavior before confirming the implementation is done.**

## Framework & Standards

### IX. Framework & State
Vue is the chosen framework, with routing/state decisions made once in Phase 1 and applied consistently after.

### X. Naming Consistency
"CampusHub" MUST be used everywhere — no "EduPortal" strings anywhere in the app.

### XI. Dropped Screens
Known duplicates are dropped and not carried forward: `unauthorized_403_2` (duplicate of _1) and `course_dashboard_faculty` (superseded by _v2).

### XII. API Configuration & Verification
The frontend MUST save the backend base URL in an environment variable (e.g., `.env`) so it can be easily edited in the future without modifying code. The local backend URL is `http://127.0.0.1:8000/`. When implementing features, the LLM MUST verify/check if the backend is running at this port to properly test the integration. **The LLM MUST test the backend endpoints (e.g., by calling the API in the terminal using curl, or creating a temporary test file) to make sure the API integration works properly before or during integration.**

### XIII. Soft Delete for Active Models
Any model that has an `active` attribute MUST NOT be hard-deleted. Instead, delete operations MUST simply patch the model's status to `active=False`.

### XIV. Backend-Driven UI & Pages
When creating pages that display backend data, the UI MUST depend on the backend and MUST NOT be built with mock data. The LLM MUST read the backend index (`backend_endpoints_index.md`) to understand what is needed before creating the pages.

### XV. API Client Generation & Hooks
The UI code MUST rely exclusively on the Orval-generated Vue Query hooks located in `frontend/src/api/` as the first choice for all API calls. Manual Axios or Fetch calls should be avoided unless an endpoint does not exist in the OpenAPI spec.

## Governance

This Constitution supersedes all other practices. All LLMs generating plans, specifications, or implementing tasks MUST adhere to these rules. Any changes to the UI must follow the mandatory skill reading and verification steps.

**Version**: 1.6.0 | **Ratified**: 2026-07-08 | **Last Amended**: 2026-07-09
