from rest_framework import serializers as drf_serializers
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.shortcuts import get_object_or_404
from courses.models import CourseFaculty, Enrollment
from rest_framework.exceptions import PermissionDenied

from .models import Assignment, Submission
from .permissions import IsAssignedFaculty, IsEnrolledStudent
from .serializers import (
    AssignmentSerializer,
    AssignmentWriteSerializer,
    GradeSubmissionSerializer,
    SubmissionCreateSerializer,
    SubmissionSerializer,
)
from .docs import assignment_view_schema, submission_view_schema


@assignment_view_schema
class AssignmentViewSet(viewsets.ModelViewSet):
    """
    CRUD for course assignments.

    Permission matrix
    -----------------
    list / retrieve    → IsAuthenticated + (IsEnrolledStudent | IsAssignedFaculty)
    create / update
    / partial_update
    / destroy          → IsAuthenticated + IsAssignedFaculty
    """

    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return (
            Assignment.objects.filter(course_id=self.kwargs["course_code"])
            .select_related("course", "created_by")
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return AssignmentWriteSerializer
        return AssignmentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            # Both enrolled students and course faculty can read
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAssignedFaculty()]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if self.action in ("list", "retrieve") and not self._can_read(request):
            self.permission_denied(
                request,
                message="You are not enrolled in or assigned to this course.",
            )

    def _can_read(self, request) -> bool:
        """
        For read actions, allow if the user is either an enrolled student
        or a faculty assigned to the course.
        """
        user = request.user
        role = getattr(user, "role", None)
        course_code = self.kwargs["course_code"]

        if role == "student" and hasattr(user, "student_profile"):
            return Enrollment.objects.filter(
                student=user.student_profile,
                course_slot__course_id=course_code,
                status="active",
            ).exists()

        if role == "faculty" and hasattr(user, "faculty_profile"):
            return CourseFaculty.objects.filter(
                course_id=course_code,
                faculty=user.faculty_profile,
            ).exists()

        return False

    def perform_create(self, serializer):
        serializer.save(
            course_id=self.kwargs["course_code"],
            created_by=self.request.user.faculty_profile,
        )

    def get_object(self):
        obj = super().get_object()
        # For write actions enforce object-level faculty check.
        if self.action not in ("list", "retrieve"):
            perm = IsAssignedFaculty()
            if not perm.has_object_permission(self.request, self, obj):
                self.permission_denied(
                    self.request, message=perm.message
                )
        return obj


@submission_view_schema
class SubmissionViewSet(viewsets.ModelViewSet):
    """
    Manage submissions for a specific assignment.

    Permission matrix
    -----------------
    list / retrieve  → student (own only) or faculty (all)
    create           → enrolled student only (once per assignment)
    grade (PATCH)    → faculty of the course only
    update / delete  → disabled (submissions are immutable)
    """

    parser_classes = [MultiPartParser, FormParser]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def _user_can_access_submissions(self, user, assignment) -> bool:
        role = getattr(user, "role", None)
        if role == "student":
            return hasattr(user, "student_profile")
        if role == "faculty" and hasattr(user, "faculty_profile"):
            return CourseFaculty.objects.filter(
                course_id=assignment.course_id,
                faculty=user.faculty_profile,
            ).exists()
        return getattr(user, "is_staff", False)

    def get_queryset(self):
        assignment = self._get_assignment()
        user = self.request.user
        
        if not self._user_can_access_submissions(user, assignment):
            raise PermissionDenied("You do not have permission to view these submissions.")
            
        qs = Submission.objects.filter(assignment=assignment).select_related("assignment", "student")
        
        if getattr(user, "role", None) == "student" and hasattr(user, "student_profile"):
            qs = qs.filter(student=user.student_profile)
            
        return qs.order_by("-submitted_at")

    def get_serializer_class(self):
        if self.action == "create":
            return SubmissionCreateSerializer
        if self.action == "grade":
            return GradeSubmissionSerializer
        return SubmissionSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        if self.action == "create":
            return [IsAuthenticated(), IsEnrolledStudent()]
        if self.action == "grade":
            return [IsAuthenticated(), IsAssignedFaculty()]
        return [IsAuthenticated(), IsAssignedFaculty()]

    def _get_assignment(self):
        return get_object_or_404(
            Assignment, pk=self.kwargs["assignment_pk"]
        )

    def perform_create(self, serializer):
        assignment = self._get_assignment()
        student_profile = self.request.user.student_profile

        if not Enrollment.objects.filter(
            student=student_profile,
            course_slot__course_id=assignment.course_id,
            status="active",
        ).exists():
            raise drf_serializers.ValidationError(
                "You are not enrolled in this course."
            )

        serializer.save(
            assignment=assignment,
            student=student_profile,
        )

    @action(detail=True, methods=["patch"], url_path="grade")
    def grade(self, request, *args, **kwargs):
        submission = self.get_object()

        perm = IsAssignedFaculty()
        if not perm.has_object_permission(request, self, submission):
            self.permission_denied(request, message=perm.message)

        serializer = GradeSubmissionSerializer(
            submission, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        submission.refresh_from_db()

        return Response(
            SubmissionSerializer(submission).data,
            status=status.HTTP_200_OK,
        )
