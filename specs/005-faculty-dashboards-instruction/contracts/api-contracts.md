# API Interface Contracts: Faculty Dashboards & Instruction

All endpoints reside under `/api/v1`. Authentication requires a Bearer JWT token with `faculty` role claims.

---

## 1. Courses

### `GET /courses/`
Lists courses assigned to the authenticated faculty member.

#### Response `200 OK`
```json
[
  {
    "course_code": "cs101",
    "course_name": "Introduction to Computer Science",
    "credit_hours": 3,
    "department": "CS",
    "description": "Foundational programming and algorithmic thinking.",
    "created_by": "ADMIN01",
    "prerequisites": []
  }
]
```

### `GET /courses/{course_code}/`
Retrieves full details for a specific course.

#### Response `200 OK`
```json
{
  "course_code": "cs101",
  "course_name": "Introduction to Computer Science",
  "credit_hours": 3,
  "department": "CS",
  "description": "Foundational programming and algorithmic thinking.",
  "created_by": "ADMIN01",
  "prerequisites": []
}
```

---

## 2. Course Materials (Contents)

### `GET /{course_code}/contents/`
Lists all PDF materials uploaded for the course.

#### Response `200 OK`
```json
[
  {
    "id": 14,
    "course": "cs101",
    "uploaded_by": "DR001",
    "title": "Lecture 1: Introduction & Environment Setup",
    "type": "pdf",
    "file": "/media/materials/cs101/Lecture_1_uuid.pdf",
    "size_bytes": 2451000,
    "indexing_status": "completed",
    "indexing_error": null,
    "indexed_at": "2026-07-22T10:30:00Z",
    "uploaded_at": "2026-07-22T10:25:00Z"
  }
]
```

### `POST /{course_code}/contents/`
Uploads a new PDF document.
- **Content-Type**: `multipart/form-data`

#### Request Body
| Form Key | Type | Description |
|----------|------|-------------|
| `title` | string | Material title |
| `file` | binary/file | PDF file binary (<= 50MB, `.pdf`) |

#### Response `201 Created`
```json
{
  "id": 15,
  "course": "cs101",
  "uploaded_by": "DR001",
  "title": "Lecture 2: Control Flow",
  "type": "pdf",
  "file": "/media/materials/cs101/Lecture_2_uuid.pdf",
  "size_bytes": 1820000,
  "indexing_status": "pending",
  "indexing_error": null,
  "indexed_at": null,
  "uploaded_at": "2026-07-22T11:00:00Z"
}
```

### `DELETE /{course_code}/contents/{id}/`
Deletes a course material.

#### Response `204 No Content`
*(Empty response)*

#### Error Response `400 Bad Request` (If indexing in progress)
```json
{
  "detail": "Cannot delete material while AI indexing is in progress."
}
```

---

## 3. Quizzes & Question Management

### `GET /{course_code}/quiz/`
Lists all quizzes configured for the course.

#### Response `200 OK`
```json
[
  {
    "id": 4,
    "title": "Midterm Assessment Quiz",
    "description": "Covers chapters 1 through 4.",
    "duration_minutes": 45,
    "question_count": 10
  }
]
```

### `GET /{course_code}/quiz/{id}/`
Retrieves quiz details including all questions with faculty answer keys (`correct_choice`).

#### Response `200 OK`
```json
{
  "id": 4,
  "title": "Midterm Assessment Quiz",
  "description": "Covers chapters 1 through 4.",
  "duration_minutes": 45,
  "questions": [
    {
      "id": 101,
      "text": "What is the time complexity of binary search?",
      "order": 0,
      "marks": 5,
      "question_type": "mcq",
      "choice_1": "O(1)",
      "choice_2": "O(log n)",
      "choice_3": "O(n)",
      "choice_4": "O(n^2)",
      "correct_choice": 2
    },
    {
      "id": 102,
      "text": "Explain the difference between a process and a thread.",
      "order": 1,
      "marks": 10,
      "question_type": "essay",
      "choice_1": "",
      "choice_2": "",
      "choice_3": "",
      "choice_4": "",
      "correct_choice": null
    }
  ]
}
```

### `POST /{course_code}/quiz/`
Creates a quiz with nested questions.
- **Content-Type**: `application/json`

#### Request Body
```json
{
  "title": "Quiz 1: Syntax & Variables",
  "description": "Short quiz on variables and scopes.",
  "duration_minutes": 20,
  "questions": [
    {
      "text": "Which keyword defines an immutable variable in JavaScript?",
      "order": 0,
      "marks": 2,
      "question_type": "mcq",
      "choice_1": "var",
      "choice_2": "let",
      "choice_3": "const",
      "choice_4": "def",
      "correct_choice": 3
    }
  ]
}
```

#### Response `201 Created`
```json
{
  "id": 5,
  "title": "Quiz 1: Syntax & Variables",
  "description": "Short quiz on variables and scopes.",
  "duration_minutes": 20,
  "questions": [
    {
      "id": 103,
      "text": "Which keyword defines an immutable variable in JavaScript?",
      "order": 0,
      "marks": 2,
      "question_type": "mcq",
      "choice_1": "var",
      "choice_2": "let",
      "choice_3": "const",
      "choice_4": "def",
      "correct_choice": 3
    }
  ]
}
```

### `PUT /{course_code}/quiz/{id}/`
Updates an existing quiz and replaces all nested questions atomically.
- **Content-Type**: `application/json`

#### Response `200 OK`
*(Returns updated Quiz object)*

#### Error Response `400 Bad Request` (If submissions exist)
```json
{
  "detail": "Cannot edit a quiz that already has student submissions."
}
```

### `DELETE /{course_code}/quiz/{id}/`
Deletes an existing quiz.

#### Response `204 No Content`
*(Empty response)*

#### Error Response `400 Bad Request` (If submissions exist)
```json
{
  "detail": "Cannot delete a quiz that already has student submissions."
}
```
