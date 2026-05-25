import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from dotenv import load_dotenv

try:
    from google import genai
except ImportError:  # pragma: no cover
    genai = None

try:
    from PyPDF2 import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None

load_dotenv()

DEFAULT_EMBEDDING_MODEL = "gemini-embedding-3-large"
DEFAULT_TEXT_MODEL = "gemini-3.1-flash-lite-preview"


@dataclass
class DocChunk:
    id: str
    text: str
    source: str
    metadata: Dict[str, str]


def get_gemini_api_key(api_key: Optional[str] = None) -> str:
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is required. Set it in the environment or pass api_key explicitly.")
    return key


def get_gemini_client(api_key: Optional[str] = None):
    if genai is None:
        raise ImportError(
            "The google-genai package is not installed. Install it with `pip install google-genai python-dotenv`."
        )
    return genai.Client(api_key=get_gemini_api_key(api_key))


def load_professor_materials(
    folder_path: str,
    extensions: Sequence[str] = (".txt", ".md", ".pdf"),
    chunk_size: int = 500,
    overlap: int = 100,
) -> List[DocChunk]:
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Material folder does not exist: {folder}")

    if PdfReader is None:
        raise ImportError(
            "PyPDF2 is required to load PDF materials. Install it with `pip install PyPDF2`."
        )

    chunks: List[DocChunk] = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.suffix.lower() in extensions:
            if path.suffix.lower() == ".pdf":
                text = extract_text_from_pdf(path).strip()
            else:
                text = path.read_text(encoding="utf-8", errors="ignore").strip()

            if not text:
                continue
            for index, chunk_text in enumerate(chunk_texts(text, chunk_size, overlap)):
                chunks.append(
                    DocChunk(
                        id=f"{path.name}-{index}",
                        text=chunk_text,
                        source=str(path.relative_to(folder)),
                        metadata={"filename": path.name, "path": str(path)},
                    )
                )
    return chunks


def extract_text_from_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    text_parts: List[str] = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts)


def chunk_texts(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    words = text.split()
    chunks: List[str] = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks


def create_embeddings(
    texts: List[str],
    api_key: Optional[str] = None,
    model: str = DEFAULT_EMBEDDING_MODEL,
) -> List[List[float]]:
    client = get_gemini_client(api_key)
    response = client.embeddings.create(model=model, input=texts)

    if hasattr(response, "data"):
        return [item.embedding for item in response.data]

    if isinstance(response, dict) and "data" in response:
        return [item["embedding"] for item in response["data"]]

    raise RuntimeError("Unexpected embeddings response format from Gemini.")


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    numerator = sum(x * y for x, y in zip(a, b))
    sum_a = sum(x * x for x in a)
    sum_b = sum(y * y for y in b)
    if sum_a == 0 or sum_b == 0:
        return 0.0
    return numerator / ((sum_a ** 0.5) * (sum_b ** 0.5))


def find_relevant_chunks(
    question: str,
    chunks: List[DocChunk],
    chunk_embeddings: List[List[float]],
    api_key: Optional[str] = None,
    top_k: int = 4,
    embedding_model: str = DEFAULT_EMBEDDING_MODEL,
) -> List[Tuple[DocChunk, float]]:
    if not chunks or not chunk_embeddings:
        return []

    query_embedding = create_embeddings([question], api_key=api_key, model=embedding_model)[0]
    scores = [cosine_similarity(query_embedding, embedding) for embedding in chunk_embeddings]
    ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    return [(chunks[i], scores[i]) for i in ranked_indices[:top_k]]


def compose_context_from_chunks(
    relevant_chunks: List[Tuple[DocChunk, float]],
    max_chars: int = 3000,
) -> str:
    context_parts = []
    total = 0
    for chunk, score in relevant_chunks:
        part = f"Source: {chunk.source}\n{chunk.text}\n"
        if total + len(part) > max_chars:
            break
        context_parts.append(part)
        total += len(part)
    return "\n---\n".join(context_parts)


def build_grading_prompt(
    question: str,
    student_answer: str,
    context: Optional[str],
    allow_external_knowledge: bool = False,
) -> str:
    prompt = [
        "You are an exam grader for the Campus Hub system.",
        "Evaluate the student answer strictly using only the provided professor material.",
        "If the material does not contain enough information to answer the question, say 'INSUFFICIENT_MATERIAL' and then provide a concise alternative answer.",
        "Give a numeric score out of 100, a short rationale, and list the exact sources used.",
        "Do not fabricate details that are not supported by the material.",
        "If external knowledge is allowed, note that the answer may use general academic context only when material is insufficient.",
        "",
    ]

    if context:
        prompt.append("Professor material: \n" + context)
    else:
        prompt.append("Professor material: [no relevant content found]")

    prompt.extend(
        [
            "",
            f"Question: {question}",
            f"Student Answer: {student_answer}",
            "",
            "Answer format:\nScore: <0-100>\nRationale: <short grading reasoning>\nSources: <filename or chunk references>\nConclusion: <final decision>\n",
        ]
    )

    if allow_external_knowledge:
        prompt.append(
            "If the professor material is insufficient, you may use general academic knowledge, but clearly note that the answer is not fully supported by the uploaded material."
        )
    else:
        prompt.append(
            "Use only the uploaded professor material. If the material does not support a valid grade, answer with INSUFFICIENT_MATERIAL."
        )

    return "\n".join(prompt)


def extract_text_from_response(response) -> str:
    if hasattr(response, "text"):
        return response.text
    if hasattr(response, "generated_text"):
        return response.generated_text
    if hasattr(response, "response"):
        return response.response
    if isinstance(response, dict):
        if "text" in response:
            return response["text"]
        if "generated_text" in response:
            return response["generated_text"]
        if "output" in response:
            return response["output"]
    raise RuntimeError("Unable to parse response text from Gemini response.")


def generate_with_gemini(
    prompt: str,
    api_key: Optional[str] = None,
    model: str = DEFAULT_TEXT_MODEL,
    temperature: float = 0.0,
    max_output_tokens: int = 768,
) -> str:
    client = get_gemini_client(api_key)
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )
    return extract_text_from_response(response)


def grade_student_submission(
    question: str,
    student_answer: str,
    material_folder: str,
    api_key: Optional[str] = None,
    similarity_threshold: float = 0.70,
    top_k: int = 4,
    allow_external_knowledge: bool = False,
) -> str:
    chunks = load_professor_materials(material_folder)
    if not chunks:
        raise ValueError("No professor materials were loaded from the folder.")

    chunk_embeddings = create_embeddings([chunk.text for chunk in chunks], api_key=api_key)
    relevant_chunks = find_relevant_chunks(
        question,
        chunks,
        chunk_embeddings,
        api_key=api_key,
        top_k=top_k,
    )

    best_score = relevant_chunks[0][1] if relevant_chunks else 0.0
    context = None
    if best_score >= similarity_threshold:
        context = compose_context_from_chunks(relevant_chunks)

    prompt = build_grading_prompt(
        question,
        student_answer,
        context,
        allow_external_knowledge=allow_external_knowledge,
    )

    answer = generate_with_gemini(prompt, api_key=api_key)
    return answer


def answer_quiz_question(
    question: str,
    material_folder: str,
    api_key: Optional[str] = None,
    top_k: int = 4,
    similarity_threshold: float = 0.70,
    allow_external_knowledge: bool = False,
) -> str:
    chunks = load_professor_materials(material_folder)
    if not chunks:
        raise ValueError("No professor materials were loaded from the folder.")

    chunk_embeddings = create_embeddings([chunk.text for chunk in chunks], api_key=api_key)
    relevant_chunks = find_relevant_chunks(
        question,
        chunks,
        chunk_embeddings,
        api_key=api_key,
        top_k=top_k,
    )

    best_score = relevant_chunks[0][1] if relevant_chunks else 0.0
    context = None
    if best_score >= similarity_threshold:
        context = compose_context_from_chunks(relevant_chunks)

    prompt = [
        "You are a Campus Hub academic assistance system.",
        "Use only the provided professor material to answer the question.",
        "If the professor material does not contain a valid answer, say 'INSUFFICIENT_MATERIAL' first and then provide a short fallback answer.",
        "",
    ]

    if context:
        prompt.append("Professor material:\n" + context)
    else:
        prompt.append("Professor material: [no relevant content found]")

    prompt.extend([
        "",
        f"Question: {question}",
        "",
        "Answer format:\nResponse: <answer>\nSources: <source references or 'none'>\n",
    ])

    if allow_external_knowledge:
        prompt.append(
            "If the uploaded material is insufficient, you may use general academic knowledge, but clearly label any knowledge that is not grounded in the professor material."
        )
    else:
        prompt.append(
            "Use only the uploaded professor material. If the material is insufficient, answer with INSUFFICIENT_MATERIAL."
        )

    return generate_with_gemini("\n".join(prompt), api_key=api_key)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Function-based RAG grader for Campus Hub.")
    parser.add_argument("--materials", required=True, help="Folder containing professor materials")
    parser.add_argument("--question", required=True, help="Question to answer or grade")
    parser.add_argument("--student-answer", default=None, help="Student answer text to grade")
    parser.add_argument("--fallback", action="store_true", help="Allow fallback to external knowledge only if there is no valid material answer")
    parser.add_argument("--api-key", default=None, help="Gemini API key (optional if GEMINI_API_KEY is set)")

    args = parser.parse_args()

    if args.student_answer:
        output = grade_student_submission(
            question=args.question,
            student_answer=args.student_answer,
            material_folder=args.materials,
            api_key=args.api_key,
            allow_external_knowledge=args.fallback,
        )
    else:
        output = answer_quiz_question(
            question=args.question,
            material_folder=args.materials,
            api_key=args.api_key,
            allow_external_knowledge=args.fallback,
        )

    print(output)
