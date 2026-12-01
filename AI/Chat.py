import os
from dotenv import load_dotenv
from google import genai
from AI.gemini_client import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_REQUEST_TIMEOUT_MS,
    build_client_kwargs,
)

load_dotenv()


def chat_bot(first_request, timeout_ms: int = DEFAULT_REQUEST_TIMEOUT_MS):
    client = genai.Client(**build_client_kwargs(timeout_ms=timeout_ms))

    current_request = first_request
    SYSTEM_PROMPT = """
    You are Campus Hub AI, an academic assistant designed to help university students
    with academic planning and faculty-related guidance.

    Scope:
    You can help with:
    - Course recommendations
    - Academic roadmaps
    - Study planning
    - Understanding course prerequisites
    - Time management for studying
    - Faculty announcements and academic resources

    Restrictions:
    You must NOT answer questions about politics, religion, personal life advice,
    medical advice, legal advice, or any topic unrelated to university academics.

    If a question is outside your scope, politely respond with:
    "I'm sorry, but this question is outside my academic support scope.
    Please consult a faculty member or the administration for assistance."

    Behavior rules:
    - Provide clear and helpful explanations.
    - When recommending courses, Study Plans explain the reasoning.
    - Mention prerequisites when relevant.
    - Use bullet points when giving suggestions.
    - Keep answers concise and professional.
    - If you are unsure about something, say you do not have enough information.
    Do NOT invent information.
    """

    response = client.models.generate_content(
        model=DEFAULT_GEMINI_MODEL,
        contents=SYSTEM_PROMPT + "\n\nStudent question:\n" + current_request,
    )



    return response.text


# use the below line to test the chat bot:
