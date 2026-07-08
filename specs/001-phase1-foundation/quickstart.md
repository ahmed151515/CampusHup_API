# Phase 1: Quickstart & Validation

## Prerequisites
- Node.js installed
- Backend running locally for auth endpoints

## Setup
```bash
cd frontend
npm install

# Create environment configuration
echo "VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1" > .env
```

## Running
```bash
npm run dev
```

## Validation Scenarios
1. **Routing Shell**: Navigate to `/unbuilt-route` and verify the "Not Yet Available" stub appears within the main layout.
2. **Auth Flow**: Navigate to `/login`, submit credentials, verify redirection to the appropriate role-specific dashboard.
3. **Role Guards**: Log in as a Student, then manually navigate to an Admin route (e.g., `/manage-students`). Verify redirection to the 403 Unauthorized page.
4. **Shell Adaptation**: Log in as different roles and verify the `SideNavBar` title changes (Admin Panel vs Faculty Portal vs Student Portal).
