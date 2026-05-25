# Campus Hub Function-Based RAG Grading System

This repository contains a small function-based Retrieval-Augmented Generation (RAG) system for grading quiz/exam answers using professor-uploaded material.

## What it does

- Loads course content and professor materials from a folder
- Splits documents into searchable chunks
- Uses Gemini embeddings to find the most relevant paragraphs
- Builds a context prompt from material only
- Sends the prompt to Gemini to grade a student answer or answer a question
- Falls back to general answer generation only when professor material is insufficient

## Files

- `rag_system.py` - main RAG functionality and grading functions
- `requirements.txt` - Python dependencies
- `.env.example` - example environment file

## Setup

1. Create a Python environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and add your Gemini API key:

```bash
copy .env.example .env
```

3. Put professor materials in a folder such as `materials/`.
   - Supported file types: `.txt`, `.md`, `.pdf`

## Usage

### Grade a student answer

```bash
python rag_system.py --materials materials --question "What is the main goal of network security?" --student-answer "It protects data and systems from attacks." --fallback
```

### Answer a quiz/exam question

```bash
python rag_system.py --materials materials --question "Describe the CIA triad." --fallback
```

## Backend integration

Import functions from `rag_system.py` in your backend service:

```python
from rag_system import grade_student_submission, answer_quiz_question

result = grade_student_submission(
    question=question_text,
    student_answer=student_answer,
    material_folder="materials",
    api_key=os.getenv("GEMINI_API_KEY"),
    allow_external_knowledge=False,
)
```

## Notes

- The system is designed to use uploaded professor material first.
- `allow_external_knowledge=False` ensures the model must rely on material or respond with `INSUFFICIENT_MATERIAL`.
- Use the graded output to automate exam scoring while retaining transparency from source content.
