from rest_framework import viewsets, status
from rest_framework.response import Response

from common.permissions import IsAdmin, IsAdminOrStudent
from courses.models import Enrollment
from courses.serializers import EnrollmentSerializer
from .docs.enrollment import enrollment_view_schema


@enrollment_view_schema
class EnrollmentViewSet(viewsets.ModelViewSet):
    """v2 enrollment with prerequisite gate.

    POST /api/v2/courses/enrollments/
      - Student payload:  {"course": "<code>"}
      - Admin payload:    {"student": <pk>, "course": "<code>"}
    """

    serializer_class = EnrollmentSerializer
    permission_classes = [IsAdminOrStudent]

    def get_permissions(self):
        if self.action in {"update", "partial_update", "destroy"}:
            return [IsAdmin()]
        return [permission() for permission in self.permission_classes]

    def get_queryset(self):
        user = self.request.user
        qs = Enrollment.objects.select_related("student__user", "course_slot__course")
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
        course_slot = serializer.validated_data["course_slot"]

        # Guard against duplicate enrollment (same as v1)
        if Enrollment.objects.filter(student=student, course_slot=course_slot).exists():
            return Response(
                {"detail": "This student is already enrolled in this course slot."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
