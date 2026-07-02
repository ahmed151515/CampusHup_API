from rest_framework import viewsets, status, serializers

from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from ..models import User
from ..serializers import StudentSerializer
from common.permissions import IsAdmin, IsStudent
from courses.models import Curriculum
from common.eligibility import (
    get_eligible_required_slots,
    get_eligible_elective_slots,
)
from common.formatters import (
    format_required_slots,
    format_elective_slots,
)
from .docs.student import student_view_schema

@student_view_schema
class StudentViewSet(viewsets.ModelViewSet):
    """
    Student ViewSet handling student creation, retrieval, and curriculum logic.
    """
    serializer_class = StudentSerializer
    lookup_field = "college_id"
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(
            role="student",
            is_active=True,
        ).select_related("student_profile")

    def perform_create(self, serializer):
        from ..models import Department
        data = serializer.validated_data.copy()
        if "department" not in data:
            dept, _ = Department.objects.get_or_create(code="03", defaults={"name": "cs"})
            data["department"] = dept
        user = User.objects.create_student(data)
        return user

    def perform_destroy(self, instance):
        # soft delete — never hard delete
        instance.is_active = False
        instance.save()

    def get_permissions(self):
        match self.action:
            case "refresh_gpa" | "assign_curriculum":
                perms = [IsAdmin]
            case "my_curriculum" | "my_eligible_courses" | "my_graduation_audit":
                perms = [IsStudent]
            case _:
                perms = self.permission_classes
        return [p() for p in perms] if isinstance(perms[0], type) else perms

    @action(
        detail=True,
        methods=["post"],
        url_path="refresh-gpa",
    )
    def refresh_gpa(self, request, college_id=None):
        """Recalculate and return the student's current GPA.

        POST /api/v2/students/{college_id}/refresh-gpa/
        Returns: {"gpa": "3.43"}
        """
        student = self.get_object()          # 404 if not found
        student.student_profile.refresh_gpa()
        student.student_profile.refresh_from_db()
        return Response(
            {"gpa": str(student.student_profile.gpa)},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["patch"], url_path="assign-curriculum")
    def assign_curriculum(self, request, college_id=None):
        student = self.get_object()
        curriculum_id = request.data.get("curriculum")
        if not curriculum_id:
            return Response({"detail": "curriculum field is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            curriculum = Curriculum.objects.get(pk=curriculum_id)
            student.student_profile.curriculum = curriculum
            student.student_profile.save()
            return Response({"detail": "Curriculum assigned successfully."}, status=status.HTTP_200_OK)
        except Curriculum.DoesNotExist:
            return Response({"detail": "Curriculum not found."}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=["get"], url_path="me/curriculum")
    def my_curriculum(self, request):
        profile = request.user.student_profile
        try:
            return Response(profile.curriculum_study_plan(), status=status.HTTP_200_OK)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["get"], url_path="me/eligible-courses")
    def my_eligible_courses(self, request):
        profile = request.user.student_profile
        try:
            req_slots = get_eligible_required_slots(profile)
            elec_slots = get_eligible_elective_slots(profile)
            return Response(
                {
                    "eligible_required": format_required_slots(req_slots),
                    "eligible_elective": format_elective_slots(elec_slots),
                },
                status=status.HTTP_200_OK,
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["get"], url_path="me/graduation-audit")
    def my_graduation_audit(self, request):
        profile = request.user.student_profile
        try:
            return Response(profile.graduation_audit(), status=status.HTTP_200_OK)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
