# Data Model: Phase 1 Shared Pages

## Authenticated User

**Purpose**: Represents the signed-in user and the role-aware data needed for
home routing and profile display.

**Fields**:
- `college_id`: unique visible identifier
- `first_name`
- `last_name`
- `email`
- `role`
- `role_profile`: nested role-specific details for student, faculty, or admin

**Relationships**:
- Belongs to zero or more `ChatGroup` records through membership
- Owns zero or more `ChatMessage` records as sender

**Validation / Rules**:
- Requires valid credentials for session creation
- Role determines home-page routing
- Profile is read-only in this phase

## Auth Session

**Purpose**: Tracks the browser-side authenticated session lifecycle.

**Fields**:
- `access_token`
- `refresh_token`
- `session_status`: anonymous, authenticating, authenticated, refreshing,
  expired
- `current_user`: decoded identity from the JWT access token claims (`role`,
  `first_name`, `last_name`); full profile loaded separately from
  `/accounts/me/` only when the profile page is opened

**State transitions**:
- `anonymous -> authenticating` on login submit
- `authenticating -> authenticated` on token success; role decoded from
  JWT claims immediately; home routing starts without a follow-up request
- `authenticated -> refreshing` during silent renewal
- `refreshing -> authenticated` on refresh success; claims re-decoded from
  new access token
- `refreshing -> expired` on refresh failure
- `authenticated -> anonymous` on logout or forced session reset

## Password Reset Request

**Purpose**: Captures the reset initiation flow based on college ID.

**Fields**:
- `college_id`
- `submission_status`
- `detail_message`

**Validation / Rules**:
- College ID is required
- Result message remains generic regardless of account existence

## Password Reset Confirmation

**Purpose**: Captures completion of the reset flow.

**Fields**:
- `code`
- `password`
- `confirm_password`
- `submission_status`
- `detail_message`
- `field_errors`

**Validation / Rules**:
- `code` comes from the request URL and must be present
- `password` and `confirm_password` must match before submission
- Backend password rules remain authoritative

## Chat Group

**Purpose**: Represents a course conversation the user can access.

**Fields**:
- `id`
- `course_code`
- `course_name`

**Relationships**:
- Has many `ChatMessage` records
- Has many member users through backend-managed membership

**Validation / Rules**:
- Only authenticated members can view a group
- Empty group list is a valid state

## Chat Message

**Purpose**: Represents one course conversation entry.

**Fields**:
- `id`
- `content`
- `sender.college_id`
- `sender.full_name`
- `created_at`

**Relationships**:
- Belongs to one `ChatGroup`
- Belongs to one sender `Authenticated User`

**Validation / Rules**:
- Content is required
- Content max length is 2000 characters
- Messages are loaded paginated from REST history and appended live from
  WebSocket broadcasts

## Shared Error State

**Purpose**: Standardizes shared recovery pages for route and request failures.

**Fields**:
- `type`: unauthorized, not_found, server_error
- `title`
- `message`
- `primary_action`
- `secondary_action`
- `retry_context` when applicable

**Validation / Rules**:
- Unauthorized state must offer back and home navigation
- Not-found state must offer home navigation
- Server-error state must offer retry plus home navigation

## View Models

### Profile Section View

**Purpose**: Converts raw role-specific profile payloads into readable groups for
display.

**Fields**:
- `section_title`
- `items[]`
- `items[].label`
- `items[].value`

### Conversation Feed View

**Purpose**: Supports combined REST-history and live WebSocket rendering.

**Fields**:
- `messages[]`
- `is_loading_history`
- `is_connecting_live`
- `has_more_history`
- `send_status`
- `connection_error`
