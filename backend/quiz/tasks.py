import threading
from django.db import transaction
from django.utils import timezone
from .models import SubmissionAnswer
import logging

logger = logging.getLogger(__name__)


def run_essay_grading(answer_id: int):
    """Background thread logic for grading an essay using Gemini."""
    try:
        answer = SubmissionAnswer.objects.select_related("question__quiz").get(
            id=answer_id
        )
    except SubmissionAnswer.DoesNotExist:
        return

    try:
        from AI.RAG.grader import grader, GraderError

        result = grader(
            question=answer.question.text,
            student_answer=answer.text_answer,
            course_id=answer.question.quiz.course_id,
            max_grade=float(answer.question.marks),
        )

        if result.get("status") == "success":
            data = result.get("data")
            if hasattr(data, "model_dump"):
                data = data.model_dump()

            answer.score = data.get("assigned_score")
            answer.feedback = data.get("student_feedback", "")
            answer.referenced_sources = data.get("referenced_sources", [])

            answer.grading_status = SubmissionAnswer.STATUS_GRADED
            answer.graded_at = timezone.now()
            answer.grading_error = None

            answer.save(
                update_fields=[
                    "score",
                    "feedback",
                    "referenced_sources",
                    "grading_status",
                    "graded_at",
                    "grading_error",
                ]
            )

            quiz_sub = answer.submission
            quiz_sub.score = quiz_sub.calculate_score()
            quiz_sub.save(update_fields=["score"])

        else:
            answer.grading_status = SubmissionAnswer.STATUS_FAILED
            answer.grading_error = result.get("message", "Unknown AI grading error")
            answer.save(update_fields=["grading_status", "grading_error"])

    except GraderError as e:
        logger.warning("AI grading rejected answer %s: %s", answer_id, e)
        answer.grading_status = SubmissionAnswer.STATUS_FAILED
        answer.grading_error = str(e)
        answer.save(update_fields=["grading_status", "grading_error"])
