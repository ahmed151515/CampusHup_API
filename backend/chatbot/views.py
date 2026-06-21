# pyrefly: ignore [missing-import]
import json
from AI import chat_bot, advisor_request

from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from courses.models import Course, Enrollment
from courses.views.course_v2 import get_eligible_courses


def _fetch_department_courses(dept):
    courses = Course.objects.filter(department=dept, is_active=True).prefetch_related("prerequisites").order_by("course_code")
    course_info = []
    for course in courses:
        course_info.append({
            "course_code": course.course_code,
            "name": course.course_name,
            "credits": course.credit_hours,
            "prerequisites": [p.course_code for p in course.prerequisites.all()]
        })
    return courses, course_info


def _fetch_enrollment_summary(profile):
    enrollments = Enrollment.objects.filter(student=profile).select_related("course")
    completed_courses = []
    current_courses = []
    for e in enrollments:
        if e.status == "active":
            current_courses.append(e.course.course_code)
        elif e.status == "completed":
            completed_courses.append({
                "course_code": e.course.course_code,
                "grade": e.grade if e.grade is not None else "Pass"
            })
    return enrollments, current_courses, completed_courses


def build_academic_context(user):
    """Builds a JSON string representing the student's academic context."""
    if not hasattr(user, "student_profile"):
        return "{}"

    profile = user.student_profile
    dept = user.department

    dept_courses_qs, course_info = _fetch_department_courses(dept)
    enrollments_qs, current_courses, completed_courses = _fetch_enrollment_summary(profile)

    # Calculate eligible courses using pre-fetched data to avoid duplicate queries
    eligible_course_objects = get_eligible_courses(
        profile, 
        department_courses=dept_courses_qs, 
        enrollments=enrollments_qs
    )
    eligible_courses = [course.course_code for course in eligible_course_objects]

    context_data = {
        "student_profile": {
            "college_id": user.college_id,
            "join_year": profile.join_date_year
        },
        "department": {
            "code": dept.code,
            "name": dept.name
        },
        "gpa": float(profile.gpa),
        "completed_courses": completed_courses,
        "current_courses": current_courses,
        "eligible_courses": eligible_courses,
        "department_courses": course_info
    }
    
    return json.dumps(context_data, indent=2)


@extend_schema(
    tags=["chatbot"],
    summary="Interact with AI chatbot",
    description="Sends a query to the AI chatbot and returns the response.",
    request=inline_serializer(
        name="ChatBotRequest",
        fields={
            "message": serializers.CharField(help_text="The query/message to the chatbot")
        },
    ),
    responses={
        200: inline_serializer(
            name="ChatBotResponse",
            fields={
                "response": serializers.CharField(help_text="The chatbot's reply")
            },
        ),
        400: inline_serializer(
            name="ChatBotErrorResponse",
            fields={
                "detail": serializers.CharField()
            }
        )
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def chat_bot_view(request):
    message = request.data.get("message", "")
    if not message:
        return Response({"detail": "Message is required."}, status=status.HTTP_400_BAD_REQUEST)
        
    response = chat_bot(message)
    return Response({"response": response})


@extend_schema(
    tags=["chatbot"],
    summary="Interact with AI Academic Advisor",
    description="Sends a query to the AI Advisor along with student academic context and returns the response.",
    request=inline_serializer(
        name="AdvisorRequest",
        fields={
            "message": serializers.CharField(help_text="The query/message to the advisor")
        },
    ),
    responses={
        200: inline_serializer(
            name="AdvisorResponse",
            fields={
                "response": serializers.CharField(help_text="The advisor's reply")
            },
        ),
        403: inline_serializer(
            name="AdvisorErrorResponse",
            fields={
                "detail": serializers.CharField()
            }
        )
    },
)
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
    response = advisor_request(message, context_str)
    
    return Response({"response": response})
