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


def build_academic_context(user):
    """Builds a JSON string representing the student's academic context."""
    if not hasattr(user, "student_profile"):
        return "{}"

    profile = user.student_profile
    dept = user.department

    # Get department courses
    dept_courses = Course.objects.filter(department=dept, is_active=True).prefetch_related("prerequisites").order_by("course_code")
    
    # Map for easy lookup
    course_info = []
    for c in dept_courses:
        course_info.append({
            "course_code": c.course_code,
            "name": c.course_name,
            "credits": c.credit_hours,
            "prerequisites": [p.course_code for p in c.prerequisites.all()]
        })

    # Get enrollments
    enrollments = Enrollment.objects.filter(student=profile).select_related("course")
    
    completed_courses = []
    current_courses = []
    enrollment_map = {}
    
    for e in enrollments:
        enrollment_map[e.course.course_code] = e
        if e.status == "active":
            current_courses.append(e.course.course_code)
        elif e.status == "completed":
            completed_courses.append({
                "course_code": e.course.course_code,
                "grade": e.grade if e.grade is not None else "Pass"
            })

    # Calculate eligible courses using the centralized function
    eligible_course_objects = get_eligible_courses(profile)
    eligible_courses = [c.course_code for c in eligible_course_objects]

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
        )
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def chat_bot_view(request):
    response = chat_bot(request.data["message"])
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
