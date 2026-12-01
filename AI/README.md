# CampusHub AI & RAG Subsystem

The `AI/` package provides the Retrieval-Augmented Generation (RAG), automated essay grading, academic chatbot, and AI academic advisor capabilities for CampusHub. It is integrated directly with the Django backend and can also be configured for standalone testing.

---

## Key Capabilities

1. **Course Material Indexing (`AI/RAG/`)**
   - **`chunker.py`**: Parses uploaded PDFs (`pypdf` / `PyPDFLoader`) and splits them into overlapping semantic chunks (`RecursiveCharacterTextSplitter`, `chunk_size=800`, `chunk_overlap=150`).
   - **`embedding_model.py` & `embedder.py`**: Generates 384-dimensional normalized embeddings locally using `sentence-transformers/all-MiniLM-L6-v2`.
   - **`build_index.py` & `AI/vector_store.py`**: Upserts embedded chunks into Supabase `pgvector` (`material_chunks` table) keyed by `course_id` and `material_id`.
   - Triggered automatically when faculty upload course materials via `backend/contents/signals.py` (`transaction.on_commit`).

2. **AI Essay Grading (`AI/RAG/grader.py`, `searcher.py`)**
   - Embeds the quiz question and retrieves relevant course context via Supabase RPC `match_material_chunks` scoped to `course_id`.
   - Prompts Google Gemini (`langchain-google-genai`, `gemini-2.5-flash`) with structured output (`EvaluationSchema`: `assigned_score`, `max_score`, `rubric_justification`, `referenced_sources`, `student_feedback`).
   - Triggered asynchronously for submitted essay answers via `backend/quiz/signals.py` and `backend/quiz/tasks.py`.

3. **Academic Chatbot & Advisor (`AI/Chat.py`, `AI/Advisor.py`, `AI/gemini_client.py`)**
   - **`Chat.py`**: General academic support chatbot backed by Google Gemini (`google-genai`).
   - **`Advisor.py`**: Student-only AI academic advisor grounded in live curriculum, prerequisites, and enrollment context.
   - **`gemini_client.py`**: Shared Gemini client configuration with a 30-second HTTP timeout (`HttpOptions(timeout=30_000)`).

---

## Directory Structure

```text
AI/
├── Advisor.py              # Student AI academic advisor
├── Chat.py                 # Academic support chatbot
├── gemini_client.py        # Shared Google Gemini client configuration
├── vector_store.py         # Supabase pgvector client & upsert helpers
├── .env.example            # Standalone environment variable template
└── RAG/
    ├── build_index.py      # PDF -> chunks -> embeddings -> Supabase pgvector
    ├── chunker.py          # PDF text extraction & RecursiveCharacterTextSplitter
    ├── embedder.py         # Embedding generation wrapper
    ├── embedding_model.py  # Local all-MiniLM-L6-v2 model loader
    ├── grader.py           # Structured essay grading with Gemini + RAG
    ├── searcher.py         # Semantic similarity search via match_material_chunks
    └── requirements.txt    # Standalone RAG dependencies
```

---

## Environment Configuration

For standalone usage, copy `AI/.env.example` to `AI/.env` and set:

```env
GEMINI_API_KEY=your-google-gemini-api-key
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-service-or-anon-key
```

When running through the Django backend, these values are loaded from `backend/.env`. See the root [README.md](../README.md) for full system setup and architecture details.
