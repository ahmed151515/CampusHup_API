# CampusHub API

CampusHub is a university academic management backend and AI/RAG subsystem built with Django, Django REST Framework, Django Channels, Supabase `pgvector`, and Google Gemini. It supports role-based academic workflows for administrators, faculty, and students—covering curriculum planning, enrollment, live attendance sessions, assignments, auto-graded quizzes, real-time course chat, and AI-assisted study and advising tools.

---

## Architecture & Tech Stack

- **Web & API Framework:** Python 3.13+, Django 6.0, Django REST Framework, `drf-nested-routers`
- **Authentication:** JWT via `djangorestframework-simplejwt` (`college_id` primary key + role claims)
- **Real-Time Messaging:** Django Channels + Daphne (ASGI), `channels-redis` in production, `InMemoryChannelLayer` in dev/test
- **Database & Cache:**
  - Development / Tests: SQLite (`db.sqlite3` / `:memory:`) and `LocMemCache`
  - Production: PostgreSQL (`dj-database-url`) and Redis (`django-redis`)
- **Storage:** Local media in `dev` (`MEDIA_ROOT`), Supabase S3-compatible object storage (`django-storages[s3]`) in `base`/`prod`, `InMemoryStorage` in `test`
- **AI & RAG Pipeline:**
  - LLM: Google Gemini (`google-genai` for Chatbot/Advisor, `langchain-google-genai` `gemini-2.5-flash` for structured essay grading)
  - Embeddings: Local `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional normalized vectors)
  - PDF Parsing & Chunking: `pypdf` / `langchain-community` + `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`)
  - Vector Store: Supabase `pgvector` (`material_chunks` table + `match_material_chunks` RPC)
- **API Schema & Docs:** `drf-spectacular` (OpenAPI 3, Swagger UI, Redoc, plus custom WebSocket documentation hook)
- **Testing:** `pytest` + `pytest-django` + `pytest-asyncio`

---

## Core Modules & AI/RAG Pipeline

### Backend Apps (`backend/`)

| App | Responsibility | Base Route |
| --- | --- | --- |
| `accounts` | Custom `User` (`college_id` PK), `StudentProfile` / `FacultyProfile` / `AdminProfile`, departments, JWT auth & password reset | `/api/v1/accounts/` |
| `courses` | Courses, prerequisites, `Curriculum` / `CurriculumLevel` / `CourseSlot`, `Enrollment`, `CourseFaculty` | `/api/v1/courses/` |
| `attendances` | Timed 6-char attendance sessions, Redis/cache verification, student self-check-in, bulk present marking, summary stats | `/api/v1/<course_code>/attendance/` |
| `contents` | Course PDF material uploads and async RAG indexing status tracking (`pending`, `indexing`, `completed`, `failed`) | `/api/v1/<course_code>/contents/` |
| `assignments` | Course assignments, student file submissions, late submission detection, faculty grading | `/api/v1/<course_code>/assignments/` |
| `quiz` | MCQ & essay quizzes, server-side time-limit enforcement, automatic MCQ scoring, async AI essay grading | `/api/v1/<course_code>/quiz/` |
| `communication` | Course chat groups, paginated message history, and JWT-authenticated WebSocket chat (`ChatConsumer`) | `/api/v1/chat/` & `/ws/chat/<course_code>/` |
| `chatbot` | Academic support chatbot and student-only AI academic advisor grounded in live curriculum/enrollment context | `/api/v1/chatbot/` |

### AI & RAG Subsystem (`AI/`)

1. **Material Indexing (`AI/RAG/build_index.py`, `chunker.py`, `embedder.py`, `embedding_model.py`, `AI/vector_store.py`):**
   - Triggered via `post_save` signal in `backend/contents/signals.py` (`transaction.on_commit`).
   - Extracts text from uploaded PDFs, splits into semantic chunks, encodes vectors locally with `all-MiniLM-L6-v2`, and upserts chunks into Supabase (`material_chunks`) keyed by `course_id` and `material_id`.
2. **Essay Grading (`AI/RAG/grader.py`, `searcher.py`, `backend/quiz/tasks.py`):**
   - Triggered for submitted essay answers via `backend/quiz/signals.py`.
   - Embeds the quiz question, queries Supabase RPC `match_material_chunks` scoped to `course_id`, and prompts Gemini with structured output (`EvaluationSchema`: `assigned_score`, `max_score`, `rubric_justification`, `referenced_sources`, `student_feedback`).
3. **Chatbot & Academic Advisor (`AI/Chat.py`, `AI/Advisor.py`, `AI/gemini_client.py`):**
   - Uses a shared Gemini client configuration with a 30-second HTTP timeout (`HttpOptions(timeout=30_000)`).
   - `chatbot/views.py` maps upstream timeouts, missing configuration/service unavailability, and API errors to HTTP `504`, `503`, and `502` responses.

---

## Local Setup

### Prerequisites

- Python 3.13+
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`

### Environment Variables

Copy the example environment files and populate your credentials:

```bash
cp backend/.env.example backend/.env
cp AI/.env.example AI/.env
```

- `backend/.env.example`: documents `ENV` (`dev` | `prod` | `test`, defaults to `dev` when unset), `SECRET_KEY`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `FRONTEND_URL`, `DATABASE_URL`, `REDIS_URL`, `GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_S3_*`, and `EMAIL_HOST_*`.
- `AI/.env.example`: documents `GEMINI_API_KEY`, `SUPABASE_URL`, and `SUPABASE_KEY` for standalone AI/RAG execution.

### Install Dependencies & Run Locally

```bash
cd backend
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

For WebSocket support via ASGI (Daphne):

```bash
cd backend
uv run daphne -b 127.0.0.1 -p 8000 config.asgi:application
```

---

## API Documentation (Swagger, Redoc & WebSockets)

When the server is running:

- **Swagger UI:** `http://127.0.0.1:8000/`
- **Redoc:** `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema (YAML/JSON):** `http://127.0.0.1:8000/api/schema/`
- **WebSocket Chat Endpoint:** `ws://<host>/ws/chat/<course_code>/?token=<JWT_ACCESS_TOKEN>` (also documented inside Swagger via `communication.docs.add_websocket_paths`)

---

## Running Tests

Tests are configured in `backend/pytest.ini` (`DJANGO_SETTINGS_MODULE = config.settings.test`) using an in-memory SQLite database, in-memory storage, and in-memory Channels layer (external Gemini/Supabase calls are mocked in unit/integration tests):

```bash
cd backend
uv run pytest -q
```

---

## Known Trade-offs & Future Improvements

- **Background Threads → Distributed Task Queue:** Material indexing (`backend/contents/signals.py`) and AI essay grading (`backend/quiz/signals.py`) currently spawn Python `threading.Thread(..., daemon=True)` workers inside the web process after `transaction.on_commit`. For production scale, retries, dead-letter handling, and graceful worker restarts, these should move to a dedicated **Celery + Redis** (or similar) worker queue.
- **Document Loader Migration:** `AI/RAG/chunker.py` imports `DirectoryLoader` and `PyPDFLoader` from `langchain_community` for directory-based CLI runs, which emits a deprecation warning; migrating directory loading to standalone `pypdf` (matching `chunker_from_bytes`) would remove that dependency.
- **Session Code Collision Guard:** `AttendanceSession.start_session` generates a 6-character hex code from `uuid4()`; adding a uniqueness check against active sessions would eliminate the small collision risk at scale.
