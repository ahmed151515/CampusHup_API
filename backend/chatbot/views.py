# pyrefly: ignore [missing-import]
import json
import logging
import httpx
from google.genai import errors as genai_errors
from AI import chat_bot, advisor_request

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Q
from courses.models import Course, Enrollment, Curriculum


from common.eligibility import (
    calculate_student_level,
    get_eligible_required_slots,
    get_eligible_elective_slots,
)
from common.formatters import (
    format_required_slots,
    format_elective_slots,
)
from .docs import chat_bot_schema, advisor_schema

logger = logging.getLogger(__name__)


def _call_ai_service(fn, *args) -> Response:
    """Invoke a Gemini helper and map upstream failures to DRF error responses."""
    try:
        reply = fn(*args)
    except (TimeoutError, httpx.TimeoutException) as exc:
        logger.warning("Gemini request timed out: %s", exc)
        return Response(
            {"detail": "AI service timed out. Please try again."},
            status=status.HTTP_504_GATEWAY_TIMEOUT,
        )
    except (ValueError, genai_errors.ServerError) as exc:
        logger.warning("Gemini service unavailable or misconfigured: %s", exc)
        return Response(
            {"detail": "AI service is currently unavailable."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except genai_errors.APIError as exc:
        logger.error("Gemini upstream API error: %s", exc)
        return Response(
            {"detail": "AI upstream service returned an error."},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except Exception:
        logger.exception("Unexpected error while calling Gemini service")
        return Response(
            {"detail": "AI service failed to process the request."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    if not reply:
        return Response(
            {"detail": "AI service returned an empty response."},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    return Response({"response": reply})


def _fetch_completed_enrollments(profile) -> list[dict]:
    """Return completed enrollments as {course_code, grade} dicts."""
    return list(
        Enrollment.objects.filter(student=profile, status="completed")
        .select_related("course_slot__course")
        .values("course_slot__course__course_code", "grade")
    )


def _fetch_active_enrollments(profile) -> list[str]:
    """Return course codes of currently active enrollments."""
    return list(
        Enrollment.objects.filter(student=profile, status="active")
        .select_related("course_slot__course")
        .values_list("course_slot__course__course_code", flat=True)
    )


def _build_graduation_audit(profile, curriculum) -> dict:
    """Return graduation audit counts. Returns empty dict if no curriculum."""
    if not curriculum:
        return {}
    from courses.models import CourseSlot
    all_req = CourseSlot.objects.filter(
        curriculum_level__curriculum=curriculum, type="REQUIRED"
    ).count()
    completed_req = Enrollment.objects.filter(
        student=profile, status="completed", course_slot__type="REQUIRED"
    ).count()
    return {
        "required_completed": completed_req,
        "required_remaining": max(0, all_req - completed_req),
        "credits_completed": profile.total_hours,
        "credits_remaining": max(0, curriculum.graduation_min_credits - profile.total_hours)
        if curriculum else 0,
    }


def _serialize_curriculum(curriculum) -> dict | None:
    if not curriculum:
        return None
    return {"id": curriculum.id, "name": curriculum.name, "catalog_year": curriculum.catalog_year}


def _serialize_required_slots(slots) -> list[dict]:
    return format_required_slots(slots)


def _serialize_elective_slots(slot_dicts) -> list[dict]:
    return format_elective_slots(slot_dicts)


def build_academic_context(user) -> str:
    """Build a JSON string of the student's academic context for the AI advisor."""
    if not hasattr(user, "student_profile"):
        return "{}"

    profile = user.student_profile
    curriculum = profile.curriculum

    try:
        eligible_required = get_eligible_required_slots(profile)
        eligible_elective = get_eligible_elective_slots(profile)
    except ValueError:
        eligible_required = []
        eligible_elective = []

    current_level = calculate_student_level(profile, curriculum) if curriculum else None

    context_data = {
        "student": {
            "college_id": user.college_id,
            "name": user.get_full_name(),
            "gpa": float(profile.gpa),
            "total_hours": profile.total_hours,
            "current_level": current_level,
        },
        "curriculum": _serialize_curriculum(curriculum),
        "completed_courses": _fetch_completed_enrollments(profile),
        "active_enrollments": _fetch_active_enrollments(profile),
        "eligible_required_courses": format_required_slots(eligible_required),
        "eligible_elective_slots": format_elective_slots(eligible_elective),
        "graduation_audit": _build_graduation_audit(profile, curriculum),
    }
    return json.dumps(context_data, indent=2)


@chat_bot_schema
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def chat_bot_view(request):
    message = request.data.get("message", "")
    if not message:
        return Response({"detail": "Message is required."}, status=status.HTTP_400_BAD_REQUEST)

    return _call_ai_service(chat_bot, message)


@advisor_schema
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def advisor_view(request):
    if request.user.role != "student":
        return Response(
            {"detail": "Only students can consult the academic advisor."},
            status=status.HTTP_403_FORBIDDEN
        )

    message = request.data.get("message", "")
    if not message:
        return Response({"detail": "Message is required."}, status=status.HTTP_400_BAD_REQUEST)

    context_str = build_academic_context(request.user)
    return _call_ai_service(advisor_request, message, context_str)
