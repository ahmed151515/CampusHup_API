from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from common.permissions import IsAdmin, IsStudent
from ..permissions import CourseAccessPermission
from ..models import Course, Enrollment, CourseSlot
from ..serializers import CourseSerializer
from common.eligibility import (
    get_eligible_required_slots,
    get_eligible_elective_slots,
)
from common.formatters import (
    format_required_slots,
    format_elective_slots,
)
from .docs.course import course_view_schema

@course_view_schema
class CourseViewSet(viewsets.ModelViewSet):
    """
    CRUD operations for courses.
    """

    serializer_class = CourseSerializer
    permission_classes = [CourseAccessPermission]
    lookup_field = "course_code"

    def get_permissions(self):
        match self.action:
            case "eligible_courses":
                perms = [IsStudent]
            case "prerequisites":
                perms = [IsAuthenticated]
            case "add_prerequisite" | "remove_prerequisite":
                perms = [IsAdmin]
            case _:
                perms = super().get_permissions()
        return [p() for p in perms] if isinstance(perms[0], type) else perms

    def get_queryset(self):
        user = self.request.user
        qs = Course.objects.all().order_by("course_code")

        if not user.is_authenticated:
            return Course.objects.none()

        role = getattr(user, "role", None)
        if role == "admin":
            return qs
        elif role == "faculty":
            if hasattr(user, "faculty_profile"):
                return qs.filter(faculty_assignments__faculty=user.faculty_profile)
            return Course.objects.none()
        elif role == "student":
            if hasattr(user, "student_profile"):
                enrolled_slot_ids = Enrollment.objects.filter(
                    student=user.student_profile
                ).values_list("course_slot_id", flat=True)
                course_ids = CourseSlot.objects.filter(
                    pk__in=enrolled_slot_ids
                ).values_list("course_id", flat=True)
                return qs.filter(course_code__in=course_ids)
            return Course.objects.none()

        return Course.objects.none()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_object(self):
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        if lookup_url_kwarg in self.kwargs:
            self.kwargs[lookup_url_kwarg] = (
                self.kwargs[lookup_url_kwarg].strip().lower()
            )
        return super().get_object()

    @action(detail=True, methods=["post"], url_path="add-prerequisite")
    def add_prerequisite(self, request, course_code=None):
        course = self.get_object()
        prereq_code = request.data.get("prerequisite")

        if not prereq_code:
            return Response(
                {"prerequisite": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        prereq_code = prereq_code.strip().lower()

        if prereq_code == course.course_code:
            return Response(
                {"prerequisite": ["A course cannot be its own prerequisite."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            prereq = Course.objects.get(course_code=prereq_code)
        except Course.DoesNotExist:
            return Response(
                {"prerequisite": [f"Course '{prereq_code}' does not exist."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        course.prerequisites.add(prereq)
        serializer = self.get_serializer(course)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["delete"], url_path="remove-prerequisite")
    def remove_prerequisite(self, request, course_code=None):
        course = self.get_object()
        prereq_code = request.data.get("prerequisite")

        if not prereq_code:
            return Response(
                {"prerequisite": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        prereq_code = prereq_code.strip().lower()

        try:
            prereq = course.prerequisites.get(course_code=prereq_code)
        except Course.DoesNotExist:
            return Response(
                {
                    "prerequisite": [
                        f"'{prereq_code}' is not a prerequisite of this course."
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        course.prerequisites.remove(prereq)
        serializer = self.get_serializer(course)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"], url_path="prerequisites")
    def prerequisites(self, request, course_code=None):
        course = self.get_object()
        codes = list(course.prerequisites.values_list("course_code", flat=True))
        return Response({"prerequisites": codes}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="eligible-courses")
    def eligible_courses(self, request):
        user = request.user

        student_profile = user.student_profile
        if not student_profile.curriculum:
            return Response(
                {"detail": "Student has no assigned curriculum."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        req_slots = get_eligible_required_slots(student_profile)
        elec_slots = get_eligible_elective_slots(student_profile)
        
        return Response({
            "eligible_required": format_required_slots(req_slots),
            "eligible_elective": format_elective_slots(elec_slots),
        }, status=status.HTTP_200_OK)
