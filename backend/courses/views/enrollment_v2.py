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
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from courses.models import Enrollment
from courses.serializers_v2 import EnrollmentSerializerV2


class IsAdminOrStudent(BasePermission):
    """Allow admins and students. Block faculty and unauthenticated."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in ("admin", "student")


class EnrollmentViewSetV2(viewsets.ModelViewSet):
    """v2 enrollment with prerequisite gate.

    POST /api/v2/enrollments/
      - Student payload:  {"course": "<code>"}
      - Admin payload:    {"student": <pk>, "course": "<code>"}
    """

    serializer_class = EnrollmentSerializerV2
    permission_classes = [IsAdminOrStudent]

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
