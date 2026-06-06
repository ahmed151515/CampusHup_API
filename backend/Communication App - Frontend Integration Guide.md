# Communication App - Frontend Integration Guide

# Overview

The Communication App provides real-time course chat functionality.

Students and faculty can communicate inside course-specific chat rooms.

Each course has exactly one chat room.

Users are automatically added to course chats when:

* A student enrolls in a course.
* A faculty member is assigned to a course.

No manual chat creation exists.

No manual member management exists.

---

# Authentication

All communication endpoints require authentication.

Authentication uses JWT.

Frontend must include:

```http
Authorization: Bearer <access_token>
```

for REST API requests.

---

# REST API

## Get Available Chat Rooms

Returns all course chats available to the current user.

### Request

```http
GET /api/v1/chat/
```

### Response

```json
[
  {
    "course_code": "cs301",
    "course_name": "Operating Systems"
  },
  {
    "course_code": "cs401",
    "course_name": "Computer Networks"
  }
]
```

### Usage

Call this endpoint when:

* Opening the chat page.
* Loading sidebar chat list.
* Refreshing available chats.

---

## Get Chat History

Returns paginated message history for a course.

### Request

```http
GET /api/v1/chat/{course_code}/messages/
```

Example:

```http
GET /api/v1/chat/cs301/messages/
```

### Response

```json
{
  "count": 120,
  "next": "http://localhost:8000/api/v1/chat/cs301/messages/?page=2",
  "previous": null,
  "results": [
    {
      "id": 55,
      "content": "hello",
      "sender": {
        "id": 15,
        "college_id": "2022030075",
        "full_name": "Ahmed Arafa"
      },
      "created_at": "2026-06-06T12:00:00Z"
    }
  ]
}
```

### Usage

Call this endpoint when:

* User enters a chat room.
* User loads older messages.
* User refreshes chat history.

---

# WebSocket

Real-time messaging uses WebSocket.

---

## Connection URL

```text
ws://<host>/ws/chat/<course_code>/?token=<access_token>
```

Example:

```text
ws://localhost:8000/ws/chat/cs301/?token=eyJ...
```

---

## Connection Lifecycle

### Successful Connection

User is authenticated.

User belongs to the course chat.

Server accepts the connection.

---

### Authentication Failure

Server closes connection:

```text
4001
```

Meaning:

```text
Unauthenticated user
```

Common causes:

* Missing token
* Invalid token
* Expired token

---

### Membership Failure

Server closes connection:

```text
4003
```

Meaning:

```text
User is not a member of this chat room
```

---

### Chat Not Found

Server closes connection:

```text
4004
```

Meaning:

```text
Course chat does not exist
```

---

# Sending Messages

Frontend sends JSON.

### Format

```json
{
  "content": "Hello everyone"
}
```

### Example

```javascript
socket.send(
  JSON.stringify({
    content: "Hello everyone"
  })
);
```

---

# Receiving Messages

Server broadcasts messages to all connected users.

### Format

```json
{
  "id": 101,
  "content": "Hello everyone",
  "sender": {
    "id": 15,
    "college_id": "2022030075",
    "full_name": "Ahmed Arafa"
  },
  "created_at": "2026-06-06T12:00:00Z"
}
```

### Example

```javascript
socket.onmessage = (event) => {
  const message = JSON.parse(event.data);

  console.log(message);
};
```

---

# Error Messages

## Empty Message

Server response:

```json
{
  "error": "Message content cannot be empty."
}
```

---

## Message Too Long

Server response:

```json
{
  "error": "Message exceeds maximum length of 2000 characters."
}
```

---

# Frontend Flow

## Chat List Page

```text
GET /api/v1/chat/
        ↓
Render available courses
```

---

## User Opens Course Chat

```text
GET /api/v1/chat/cs301/messages/
        ↓
Load history
        ↓
Open WebSocket connection
```

---

## User Sends Message

```text
Frontend
    ↓
WebSocket
    ↓
Backend
    ↓
Database
    ↓
Redis
    ↓
Broadcast
    ↓
All connected users receive message
```

---

# Recommended Frontend Logic

## On Page Load

1. Fetch chat rooms.
2. Render sidebar.

---

## On Chat Open

1. Fetch message history.
2. Connect WebSocket.

---

## On WebSocket Close

If code:

```text
4001
```

Redirect user to login.

---

If code:

```text
4003
```

Show:

```text
You do not have access to this chat.
```

---

If code:

```text
4004
```

Show:

```text
Chat room not found.
```

---

## On Reconnect

If JWT token changes:

1. Close old connection.
2. Open new connection with new token.

Example:

```text
ws/chat/cs301/?token=<new_access_token>
```

---

# Message Model

Each message contains:

| Field             | Type     | Description                |
| ----------------- | -------- | -------------------------- |
| id                | integer  | Message ID                 |
| content           | string   | Message text               |
| sender.id         | integer  | User ID                    |
| sender.college_id | string   | Student/Faculty identifier |
| sender.full_name  | string   | Display name               |
| created_at        | datetime | UTC timestamp              |

---

# Current MVP Limitations

Not supported:

* Typing indicators
* Online status
* Message reactions
* Replies
* Attachments
* Images
* Voice messages
* Notifications

Text messaging only.
