# Data Model: Faculty Dashboards & Instruction

## Entity Definitions

### 1. Faculty Profile (Me / User)
Represents the authenticated faculty member interacting with the instruction modules.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `college_id` | String | Yes | Unique faculty identification code (e.g. `DR001`) |
| `first_name` | String | Yes | Faculty first name |
| `last_name` | String | Yes | Faculty last name |
| `email` | String | Yes | Academic email address |
| `department` | String | No | Department identifier/code (e.g. `CS`) |
| `role` | String | Yes | User role identifier: `'faculty'` |

---

### 2. Course (Assigned Instruction Scope)
Represents the academic course unit assigned to the faculty member.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `course_code` | String | Yes | Unique course identifier (e.g. `cs101`) |
| `course_name` | String | Yes | Descriptive title of the course |
| `credit_hours` | Integer | Yes | Credit unit weight (e.g. 3) |
| `department` | String | Yes | Department code |
| `description` | String | No | Syllabus overview and summary |
| `prerequisites` | Array\<String\> | No | List of prerequisite course codes |

---

### 3. Material (Course Content PDF)
Represents instructional documents and lecture notes uploaded for a course.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | Read-Only | Auto-generated unique identifier |
| `course` | String | Read-Only | Parent course code identifier |
| `uploaded_by` | String \| null | Read-Only | College ID of faculty uploader |
| `title` | String | Yes | Display title (max 200 characters) |
| `type` | String | Read-Only | File type (always `'pdf'`) |
| `file` | File / String | Yes | Uploaded PDF binary / storage URL |
| `size_bytes` | Integer | Read-Only | File size in bytes |
| `indexing_status` | String | Read-Only | AI status: `'pending'`, `'indexing'`, `'completed'`, `'failed'` |
| `indexing_error` | String \| null | Read-Only | Error description if AI indexing failed |
| `indexed_at` | DateTime \| null | Read-Only | Timestamp when AI indexing completed |
| `uploaded_at` | DateTime | Read-Only | Upload creation timestamp |

#### Validation Rules:
- Only `.pdf` extension and `application/pdf` MIME type are accepted.
- Maximum file size: 50 MB.
- Deletion is blocked if `indexing_status === 'indexing'`.

---

### 4. Quiz (Assessment Entity)
Represents an online assessment assigned to an active course.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | Read-Only | Auto-generated unique identifier |
| `title` | String | Yes | Quiz title (max 255 characters) |
| `description` | String | No | Quiz guidelines or instructions |
| `duration_minutes` | Integer | Yes | Server-enforced time limit (minimum 1 minute) |
| `question_count` | Integer | Read-Only | Count of questions (in list response) |
| `questions` | Array\<Question\> | Yes | Nested array of questions (write/detail responses) |
| `created_by` | String | Read-Only | Faculty uploader college ID |
| `created_at` | DateTime | Read-Only | Creation timestamp |

#### State Transitions & Deletion Rules:
- If `submissions.count > 0`, the backend rejects modifications and deletions with HTTP 400.
- Creating/updating replaces all child questions atomically.

---

### 5. Question (Nested Assessment Item)
Represents an individual multiple choice or essay question within a quiz.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | Read-Only | Unique identifier (assigned by backend) |
| `order` | Integer | Yes | Display sequence index (0-indexed, unique per quiz) |
| `question_type` | String | Yes | `'mcq'` or `'essay'` |
| `text` | String | Yes | Question prompt / problem statement |
| `marks` | Integer | Yes | Points awarded for correct answer (minimum 1) |
| `choice_1` | String | Conditional | Option 1 text (required if `question_type === 'mcq'`) |
| `choice_2` | String | Conditional | Option 2 text (required if `question_type === 'mcq'`) |
| `choice_3` | String | Conditional | Option 3 text (required if `question_type === 'mcq'`) |
| `choice_4` | String | Conditional | Option 4 text (required if `question_type === 'mcq'`) |
| `correct_choice` | Integer \| null | Conditional | Correct choice index `1`, `2`, `3`, or `4` (required if `question_type === 'mcq'`) |

#### Validation Rules:
- For `mcq`, all four choice fields (`choice_1`, `choice_2`, `choice_3`, `choice_4`) and `correct_choice` must be provided.
- For `essay`, choices are empty and `correct_choice` is `null`.
- Questions must have strictly unique `order` values.
