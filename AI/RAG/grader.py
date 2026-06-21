import os
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Add project root to sys.path so direct execution works without ImportErrors
if __name__ == "__main__":
    project_root = str(Path(__file__).resolve().parent.parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

import json
from pydantic import BaseModel, Field
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from AI.RAG.searcher import search_course_material  # Importing your IndexFlatL2 search module
from dotenv import load_dotenv

class GraderError(Exception):
    """Raised when the AI grading pipeline fails for a known, recoverable reason."""

load_dotenv()

# 1. UPDATED SCHEMA: Adjusted fields to explicitly hold source document strings
class EvaluationSchema(BaseModel):
    assigned_score: float = Field(description="The numeric grade given to the student based on correctness.")
    max_score: float = Field(description="The maximum possible marks for this question.")
    rubric_justification: str = Field(description="A detailed analysis explaining why points were awarded or deducted, explicitly comparing the answer to the course reference material.")
    referenced_sources: List[str] = Field(description="List of exact document names and slide numbers used as evidence for the grading decision (e.g., ['Chapter-3-1.pdf - Slide 12']).")
    student_feedback: str = Field(description="Constructive advice telling the student how to fix their mistakes, explicitly naming which document name and slide number they need to review.")

def grader(question: str, student_answer: str, course_id: int, max_grade: float = 10.0):
    """
    Campus Hub Grading Core.
    Queries the Supabase pgvector index for professor material for the specific course,
    packages the context (including filename and slide), and uses Gemini to output a structured JSON evaluation.
    """
    if not os.getenv("GEMINI_API_KEY"):
        return {"status": "error", "message": "GEMINI_API_KEY environment variable is missing."}

    # 2. Retrieve relevant slides using Supabase searcher (Top 3 chunks)
    search_results = search_course_material(question, course_id=course_id, k=3)
    
    if not search_results:
        raise GraderError("Could not find relevant course material to evaluate this question.")
    
    # 3. UPDATED CONTEXT EXTRACTOR: Pulling both the file source name AND the page number
    context_blocks = []
    for match in search_results:
        page_num = match.get("page_number", 0)
        file_name = match.get("file_name", "Unknown_Document")
        chunk_text = match.get("chunk_text", "")
        
        context_blocks.append(f"[Document: {file_name} | Slide Page {page_num}]: {chunk_text}")
    
    formatted_context = "\n\n".join(context_blocks)


    # 4. Initialize Gemini 
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.1,  
    )
    
    # 5. Bind structured output
    structured_llm = llm.with_structured_output(EvaluationSchema)

    # 6. UPDATED PROMPT: Giving explicit instructions to handle document name references
    grading_prompt = ChatPromptTemplate.from_template("""
    You are the core evaluation engine for the Campus Hub automated grading system. 
    Your role is to grade a student's answer objectively, fairly, and strictly according to the reference course materials provided by the professor.

    Grading Directives:
    - Compare the student's answer with the provided COURSE REFERENCE MATERIAL.
    - Award proportional partial marks if the answer is incomplete but addresses part of the question.
    - CITE both the document name and slide page number in the 'referenced_sources' array.
    - When providing 'student_feedback', you MUST explicitly specify both the document name and slide number where the correct answer can be found so they know exactly where to look.

    ---
    COURSE REFERENCE MATERIAL:
    {context}

    ---
    QUESTION TO EVALUATE: {question}
    MAXIMUM ALLOWED MARKS: {max_score}
    STUDENT'S SUBMITTED ANSWER: {student_answer}
    """)

    # 7. Compile variables into the template prompt string
    final_prompt = grading_prompt.format(
        context=formatted_context,
        question=question,
        max_score=max_grade,
        student_answer=student_answer
    )

    print("\n🔍 Querying database and routing context payload to Gemini...")
    
    try:
        # 8. Invoke the structured model
        evaluation_result = structured_llm.invoke(final_prompt)
        return {"status": "success", "data": evaluation_result}
    except Exception as e:
        raise GraderError(f"Gemini evaluation failed: {str(e)}")

# --- Local Verification Test ---
if __name__ == "__main__":
    # Test question based on the "Transparency Overview" slide found in your actual Chapter-3-1 presentation
    test_q = "What is transparency in distributed systems and what are its dimensions?"
    
    # Let's mock up a student answer that is slightly weak (names the concept but misses mentioning specific dimensions)
    test_a = "Transparency hides the internal distribution details of components from users so it looks like a single unified system, making it simpler to interact with."
    
    # Execute grading pipeline
    result = grader(test_q, test_a, course_id=1, max_grade=10.0)
    
    print("\n================ FINAL CAMPUS HUB PAYLOAD ================")
    if result["status"] == "success":
        # Dump the Pydantic data out to a pretty-printed dictionary format
        try:
            print(json.dumps(result["data"].model_dump(), indent=4)) # type: ignore
        except AttributeError:
            # Fallback if result["data"] is already a dict
            print(json.dumps(result["data"], indent=4))
    else:
        print(result)
    print("==========================================================")