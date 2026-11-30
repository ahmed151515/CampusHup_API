<!-- SPECKIT START -->
For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan at:
specs/005-faculty-dashboards-instruction/plan.md
<!-- SPECKIT END -->


## CampusHub Ground Rules

- **Design Tokens & Source of Truth:** The Stitch export is an initial idea and a visual/structural reference only. The real `backend_endpoints.md` file and the `DESIGN.md` in the repo root are the actual sources of truth. Design tokens must be pulled from the repo-root `DESIGN.md`, never from Stitch's bundled design doc.
- **Unwired Functionality:** Any page or interactive element that isn't yet connected to a real backend endpoint must show a clear, visible indicator to the user (e.g. a "not yet available" badge/disabled state) rather than silently failing or looking finished.
- **No Forward Gaps:** Phase 1 builds the complete route skeleton — every page exists as a routed stub behind the shared shell/nav from day one. Later phases fill in a stub's real content; they never introduce a page or route that didn't already exist as a link target.
- **Role Determination:** The user's role (Admin / Faculty / Student) is read from the JWT token — never from local state, a URL param, or a manual toggle. Route guards and role-based nav/UI all derive from the token's claims.
- **Code Location:** All frontend code lives in the `frontend` folder of the repo. Nothing frontend-related is placed at the repo root or mixed into backend folders.
- **Endpoint Discovery:** Endpoint usage is flexible, not phase-locked to a fixed list. The frontend can use any available endpoint to build a page. Crucially, the LLM MUST fully load and read the `backend_endpoints_index.md` file to discover available endpoints before assuming an endpoint does not exist.
- **Mandatory Skill Read:** Any LLM running `/speckit.implement` must read the `frontend-design` skill first, before writing any UI code — this applies to every phase, every time.
- **Verification:** The LLM must verify its work — routes resolve, the page renders, the intended endpoint is actually called and handled — before reporting a phase or task as finished.
- **Framework:** Vue, with routing/state decisions made once in Phase 1 and applied consistently after.
- **Naming:** "CampusHub" everywhere — no "EduPortal" strings anywhere in the app.
- **Dropped Screens:** `unauthorized_403_2` (duplicate of _1) and `course_dashboard_faculty` (superseded by _v2) are dropped and not carried forward.
- **Soft Delete for Active Models:** Any model that has an `active` attribute must not be hard-deleted. Instead, delete operations must simply patch the model's status to `active=False`.
- **Backend-Driven UI:** When creating pages that display backend data, the UI must depend on the backend and must not be built with mock data. The LLM MUST read the backend index (`backend_endpoints_index.md`) to understand what is needed before creating the pages.
- **API Client Generation & Hooks:** The UI code MUST rely exclusively on the Orval-generated Vue Query hooks located in `frontend/src/api/` as the first choice for all API calls. Manual Axios or Fetch calls should be avoided unless an endpoint does not exist in the OpenAPI spec.
## Design Context (from PRODUCT.md)
- **Register:** Product
- **Strategic Principles:** 
  - Clarity over Density
  - Approachable Utility
  - Consistent Signposting
