import os
import json
from pydantic import BaseModel, Field
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from searcher import search_course_material  # Importing your IndexFlatL2 search module
from dotenv import load_dotenv

load_dotenv()
# 1. Define the structural schema your database and frontend require
class EvaluationSchema(BaseModel):
    assigned_score: float = Field(description="The numeric grade given to the student based on correctness.")
    max_score: float = Field(description="The maximum possible marks for this question.")
    rubric_justification: str = Field(description="A detailed analysis explaining why points were awarded or deducted, explicitly comparing the answer to the slide context.")
    referenced_slides: List[str] = Field(description="List of slide pages used as absolute context for the grading decision (e.g., ['Slide Page 12']).")
    student_feedback: str = Field(description="Constructive advice telling the student how to fix their mistakes or what specific slide topic they need to re-study.")

def grader(question: str, student_answer: str, max_grade: float = 10.0):
    """
    Campus Hub Grading Core.
    Queries the exact-matching FAISS index for professor material,
    packages the context, and uses Gemini to output a structured JSON evaluation.
    """
    # Guardrail: Make sure the API key exists
    if not os.getenv("GEMINI_API_KEY"):
        return {"status": "error", "message": "GEMINI_API_KEY environment variable is missing."}

    # 2. Retrieve relevant slides using your IndexFlatL2 searcher (Top 3 chunks)
    search_results = search_course_material(question, k=3)
    
    if not search_results:
        return {"status": "error", "message": "Could not find relevant course material to evaluate this question."}
    
    # 3. Format retrieved chunks into a clean context block for Gemini
    context_blocks = []
    for doc, score in search_results:
        page_num = doc.metadata.get("page", 0) + 1  # Standardize 0-indexed slide numbers to 1-indexed for humans
        context_blocks.append(f"[Slide Page {page_num}]: {doc.page_content}")
    
    formatted_context = "\n\n".join(context_blocks)

    # 4. Initialize Gemini (gemini-2.5-flash is perfect for fast, analytical reasoning)
    # Enforce low temperature for highly consistent, strict grading
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite-preview",
        temperature=0.1,  
    )
    
    # 5. Bind your Pydantic schema to Gemini to force structured JSON outputs
    structured_llm = llm.with_structured_output(EvaluationSchema)

    # 6. Craft the explicit grading prompt template
    grading_prompt = ChatPromptTemplate.from_template("""
    You are the core evaluation engine for the Campus Hub automated grading system. 
    Your role is to grade a student's answer objectively, fairly, and strictly according to the reference course material provided by the professor.

    Grading Directives:
    - Compare the student's answer word-for-word and concept-for-concept with the COURSE REFERENCE MATERIAL.
    - If the student's answer is correct generally but contradicts or misses the specific definitions/dimensions mentioned in the provided material, grade strictly according to the course material.
    - Award proportional partial marks if the answer is incomplete but addresses part of the question.
    - Be strict but fair. Do not let the student get away with guessing or broad general claims.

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
        return {"status": "error", "message": f"Gemini evaluation failed: {str(e)}"}

# --- Local Verification Test ---
if __name__ == "__main__":
    # Test question based on the "Transparency Overview" slide found in your actual Chapter-3-1 presentation
    test_q = "What is transparency in distributed systems and what are its dimensions?"
    
    # Let's mock up a student answer that is slightly weak (names the concept but misses mentioning specific dimensions)
    test_a = "Transparency hides the internal distribution details of components from users so it looks like a single unified system, making it simpler to interact with."
    
    # Execute grading pipeline
    result = grader(test_q, test_a, max_grade=10.0)
    
    print("\n================ FINAL CAMPUS HUB PAYLOAD ================")
    if result["status"] == "success":
        # Dump the Pydantic data out to a pretty-printed dictionary format
        print(json.dumps(result["data"].model_dump(), indent=4)) # type: ignore
    else:
        print(result)
    print("==========================================================")