import os
import sys

# Fix relative import issues when running as a standalone script
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from AI.RAG.build_index import build_course_index
from AI.RAG.searcher import search_course_material
from AI.RAG.grader import grader

# --- MOCK DATA ---
TEST_COURSE_ID = 999
TEST_MATERIAL_ID = 9999
TEST_DIR = r"AI\RAG\materials"


def run_tests():
    print("===========================================")
    print("🚀 Running Full RAG Pipeline Test")
    print("===========================================\n")

    # 1. Test Index Building (Chunk -> Embed -> Supabase Insert)
    print("--- [TEST 1] Building Course Index ---")
    print("Note: This WILL insert test data into Supabase.")
    result = build_course_index(
        TEST_DIR, course_id=TEST_COURSE_ID, material_id=TEST_MATERIAL_ID
    )
    print(f"Build Result: {result}\n")

    if result.get("status") != "success":
        print("Skipping search tests due to build failure.")
        return

    # 2. Test Searching
    print("--- [TEST 2] Vector Similarity Search ---")
    test_query = "What is the main topic of these materials?"
    print(f"Searching for: '{test_query}' in Course {TEST_COURSE_ID}")

    matches = search_course_material(test_query, course_id=TEST_COURSE_ID, k=2)

    if not matches:
        print("No matches found in Supabase.")
    else:
        for i, match in enumerate(matches):
            print(
                f"Match {i + 1} | Score: {match.get('similarity', 0):.4f} | Page: {match.get('page_number')}"
            )
            print(f"Snippet: {match.get('chunk_text', '')[:100]}...\n")

    # 3. Test Grader
    print("--- [TEST 3] Grader Evaluation ---")
    student_answer = "The main topic covers fundamental concepts taught in this course."
    print(f"Evaluating Student Answer: '{student_answer}'")

    grade_result = grader(
        test_query, student_answer, course_id=TEST_COURSE_ID, max_grade=10.0
    )
    print(f"Grader Output: {grade_result}")


if __name__ == "__main__":
    run_tests()
