"""
courses/views/enrollment_v2.py — Task 8
=========================================

v2 EnrollmentViewSet.  Rules:
  • Student  → self-enrolls (student field auto-filled from request.user)
  • Admin    → can enroll any student (must supply student in payload)
  • Faculty  → 403

Prerequisite gate is enforced for ALL callers via EnrollmentSerializerV2.
The v1 CourseViewSet.enroll_student action is never modified.

Plan reference: plan.md § Task 8
"""

from rest_framework import viewsets, status
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiResponse

from accounts.permissions import IsAdmin
from courses.models import Enrollment
from courses.serializers_v2 import EnrollmentSerializerV2


class IsAdminOrStudent(BasePermission):
    """Allow admins and students. Block faculty and unauthenticated."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in ("admin", "student")


@extend_schema_view(
    list=extend_schema(
        tags=["Enrollments V2"],
        summary="List enrollments (v2)",
        description="Returns list of enrollments. Students see only their own enrollments. Admins see all."
    ),
    create=extend_schema(
        tags=["Enrollments V2"],
        summary="Create enrollment (v2)",
        description="Enrolls a student in a course. Enforces prerequisite check. Students can self-enroll; admins can enroll any student.",
        responses={
            201: EnrollmentSerializerV2,
            400: OpenApiResponse(description="Validation error: missing prerequisite, duplicate enrollment, or bad request."),
            403: OpenApiResponse(description="Permission denied."),
        }
    ),
    retrieve=extend_schema(
        tags=["Enrollments V2"],
        summary="Retrieve enrollment (v2)",
        description="Returns the details of a single enrollment record."
    ),
    update=extend_schema(
        tags=["Enrollments V2"],
        summary="Update enrollment (v2)",
        description="Full update of enrollment. Requires Admin."
    ),
    partial_update=extend_schema(
        tags=["Enrollments V2"],
        summary="Update enrollment partially (v2)",
        description="Partial update of enrollment. Requires Admin."
    ),
    destroy=extend_schema(
        tags=["Enrollments V2"],
        summary="Delete enrollment (v2)",
        description="Deletes an enrollment record. Requires Admin."
    ),
)
class EnrollmentViewSetV2(viewsets.ModelViewSet):
    """v2 enrollment with prerequisite gate.

    POST /api/v2/courses/enrollments/
      - Student payload:  {"course": "<code>"}
      - Admin payload:    {"student": <pk>, "course": "<code>"}
    """

    serializer_class = EnrollmentSerializerV2
    permission_classes = [IsAdminOrStudent]

    def get_permissions(self):
        if self.action in {"update", "partial_update", "destroy"}:
            return [IsAdmin()]
        return [permission() for permission in self.permission_classes]

    def get_queryset(self):
        user = self.request.user
        qs = Enrollment.objects.select_related("student__user", "course")
        if user.role == "admin":
            return qs.order_by("enrolled_at")
        # Students see only their own enrollments
        if user.role == "student" and hasattr(user, "student_profile"):
            return qs.filter(student=user.student_profile).order_by("enrolled_at")
        return Enrollment.objects.none()

    def create(self, request, *args, **kwargs):
        """POST — injects student for self-enrolling students."""
        data = request.data.copy()

        if request.user.role == "student":
            if not hasattr(request.user, "student_profile"):
                return Response(
                    {"detail": "Student profile not found."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Force student to be the caller — students cannot enroll others
            data["student"] = request.user.student_profile.pk

        elif request.user.role == "admin":
            # Admin must supply student explicitly
            if "student" not in data:
                return Response(
                    {"student": ["This field is required for admin enrollment."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)

        student = serializer.validated_data["student"]
        course = serializer.validated_data["course"]

        # Guard against duplicate enrollment (same as v1)
        if Enrollment.objects.filter(student=student, course=course).exists():
            return Response(
                {"detail": "This student is already enrolled in this course."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
