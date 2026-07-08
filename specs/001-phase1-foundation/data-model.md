# Phase 1: Data Model & State

## Pinia Stores

### AuthStore
- **State**:
  - `token`: string | null (JWT token stored in LocalStorage)
  - `userRole`: 'Admin' | 'Faculty' | 'Student' | null (derived from token)
  - `isAuthenticated`: boolean (computed)
- **Actions**:
  - `login(credentials)`: Calls backend, stores token, extracts role, redirects.
  - `logout()`: Clears token and state, redirects to login.
  - `checkSession()`: Validates token expiration on load, logs out if expired.
  - `resetPassword(email)`: Submits reset request.
  - `confirmPasswordReset(data)`: Confirms new password.
