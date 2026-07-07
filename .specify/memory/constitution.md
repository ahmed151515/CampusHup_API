<!-- Sync Impact Report
- Version change: 1.0.0 → 1.1.0
- Modified principles: 11 principles added/updated
- Added sections: Core Principles, Framework & Standards
- Removed sections: SECTION_2_NAME, SECTION_3_NAME
- Templates requiring updates: ✅ None required (templates are generic)
- Follow-up TODOs: None
-->

# CampusHub Frontend Constitution

## Core Principles

### I. Source of Truth & Design Tokens
The Stitch export is an initial idea and a visual/structural reference only. The real `backend_endpoints.md` file and the `DESIGN.md` in the repo root are the actual sources of truth. Design tokens MUST be pulled from the repo-root `DESIGN.md`, never from Stitch's bundled design doc.

### II. Unwired Functionality
Any page or interactive element that isn't yet connected to a real backend endpoint MUST show a clear, visible indicator to the user (e.g., a "not yet available" badge/disabled state) rather than silently failing or looking finished.

### III. No Forward Gaps
Phase 1 builds the complete route skeleton — every page exists as a routed stub behind the shared shell/nav from day one. Later phases fill in a stub's real content; they NEVER introduce a page or route that didn't already exist as a link target.

### IV. Role Determination
The user's role (Admin / Faculty / Student) MUST be read from the JWT token — never from local state, a URL param, or a manual toggle. Route guards and role-based nav/UI all derive from the token's claims.

### V. Code Location
All frontend code lives in the `frontend` folder of the repo. Nothing frontend-related is placed at the repo root or mixed into backend folders.

### VI. Endpoint Usage
Endpoint usage is flexible, not phase-locked to a fixed list. The frontend can use any available endpoint in `backend_endpoints.md` to build a page — phases describe what page/feature is being built, not a rigid pre-approved endpoint whitelist. If the backend exposes something useful for a page that wasn't anticipated, use it.

### VII. Mandatory Skill Read
Any LLM running `/speckit.implement` MUST read the `frontend-design` skill first, before writing any UI code — this applies to every phase, every time, not just once at project start.

### VIII. Verification Before Completion
The LLM MUST verify its work — routes resolve, the page renders, the intended endpoint is actually called and handled — before reporting a phase or task as finished. A task is not "done" because the code was written; it's done once it's been checked to actually work.

## Framework & Standards

### IX. Framework & State
Vue is the chosen framework, with routing/state decisions made once in Phase 1 and applied consistently after.

### X. Naming Consistency
"CampusHub" MUST be used everywhere — no "EduPortal" strings anywhere in the app.

### XI. Dropped Screens
Known duplicates are dropped and not carried forward: `unauthorized_403_2` (duplicate of _1) and `course_dashboard_faculty` (superseded by _v2).

## Governance

This Constitution supersedes all other practices. All LLMs generating plans, specifications, or implementing tasks MUST adhere to these rules. Any changes to the UI must follow the mandatory skill reading and verification steps.

**Version**: 1.1.0 | **Ratified**: 2026-07-08 | **Last Amended**: 2026-07-08
