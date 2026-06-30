from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from ..permissions import CourseAccessPermission
from ..models import Course, Enrollment, CourseSlot
from ..serializers import (
    CourseSerializer,
    EnrollmentSerializer,
    CourseFacultySerializer,
)

_V1_LEGACY_CURRICULUM_NAME = "__v1_legacy_dummy__"


@extend_schema_view(
    list=extend_schema(
        tags=["courses"],
        summary="List all courses (v1)",
        description="DEPRECATED: A newer version of this endpoint is available in v2. Returns a list of all courses.",
        deprecated=True,
    ),
    create=extend_schema(
        tags=["courses"],
        summary="Create a course (v1)",
        description="DEPRECATED: A newer version of this endpoint is available in v2. Creates a new course.",
        deprecated=True,
    ),
    retrieve=extend_schema(
        tags=["courses"],
        summary="Retrieve a course (v1)",
        description="DEPRECATED: A newer version of this endpoint is available in v2. Retrieves a single course.",
        deprecated=True,
    ),
    update=extend_schema(
        tags=["courses"],
        summary="Update a course (v1)",
        description="DEPRECATED: A newer version of this endpoint is available in v2. Fully updates a course.",
        deprecated=True,
    ),
    partial_update=extend_schema(
        tags=["courses"],
        summary="Update a course partially (v1)",
        description="DEPRECATED: A newer version of this endpoint is available in v2. Partially updates a course.",
        deprecated=True,
    ),
    destroy=extend_schema(
        tags=["courses"],
        summary="Delete a course (v1)",
        description="DEPRECATED: A newer version of this endpoint is available in v2. Deletes a course.",
        deprecated=True,
    ),
)
class CourseViewSet(viewsets.ModelViewSet):
    """
    CRUD operations for courses.

    * GET /api/v1/courses/         → list all active courses
    * POST /api/v1/courses/        → create a new course
    * GET /api/v1/courses/{id}/    → retrieve a single course
    * PUT/PATCH /api/v1/courses/{id}/ → update a course
    * DELETE /api/v1/courses/{id}/ → delete a course
    """

    serializer_class = CourseSerializer
    permission_classes = [CourseAccessPermission]
    lookup_field = "course_code"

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

    @extend_schema(
        tags=["courses"],
        summary="Enroll a student in this course (v1)",
        description="DEPRECATED: Use /api/v2/enrollments/ for v2 enrollment instead. Enroll a student into the course.",
        deprecated=True,
        request=EnrollmentSerializer,
        responses={201: EnrollmentSerializer, 400: "Bad Request"},
    )
    @action(detail=True, methods=["post"], url_path="enroll")
    def enroll_student(self, request, course_code=None):
        course = self.get_object()
        serializer = EnrollmentSerializer(data=request.data)
        if serializer.is_valid():
            student = serializer.validated_data.get("student")
            if Enrollment.objects.filter(course_slot__course=course, student=student).exists():
                return Response(
                    {"detail": "This student is already enrolled in this course."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            
            # v1 legacy support: get or create a dummy slot
            slot = self._get_or_create_v1_dummy_slot(course)
            serializer.save(course_slot=slot, academic_year="2025/2026")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        tags=["courses"],
        summary="List all students enrolled in this course",
        responses={200: EnrollmentSerializer(many=True)},
    )
    @action(detail=True, methods=["get"], url_path="enrollments")
    def list_enrollments(self, request, course_code=None):
        course = self.get_object()
        enrollments = Enrollment.objects.filter(course_slot__course=course)
        serializer = EnrollmentSerializer(enrollments, many=True)
        return Response(serializer.data)

    def _get_or_create_v1_dummy_slot(self, course):
        """Legacy v1 compatibility shim — maps old course-FK enrollments to the new slot structure.

        v1 enrollment is deprecated. All new enrollment must use v2 with a real CourseSlot.
        This method must NEVER be called from v2 code.
        """
        from courses.models import CourseSlot, CurriculumLevel, Curriculum
        from accounts.models import Department

        slot = CourseSlot.objects.filter(course=course).first()
        if slot:
            return slot

        dept = course.created_by.department if course.created_by else Department.objects.first()
        curriculum, _ = Curriculum.objects.get_or_create(
            name=_V1_LEGACY_CURRICULUM_NAME,
            defaults={
                "department": dept,
                "catalog_year": 0,
                "graduation_min_credits": 0,
                "max_credits_per_semester": 0,
                "max_credits_per_summer": 0,
            },
        )
        level, _ = CurriculumLevel.objects.get_or_create(
            curriculum=curriculum, level_number=1, defaults={"min_credits": 0}
        )
        return CourseSlot.objects.create(
            curriculum_level=level, type="REQUIRED", course=course, semester="1"
        )

    @extend_schema(
        tags=["courses"],
        summary="Assign a faculty member to this course",
        description="DEPRECATED: Use /api/v2/courses/{course_code}/faculty/ instead. Assign a lecturer or assistant to the course. Requires Admin permissions.",
        deprecated=True,
        request=CourseFacultySerializer,
        responses={201: CourseFacultySerializer, 400: "Bad Request"},
    )
    @action(detail=True, methods=["post"], url_path="assign-faculty")
    def assign_faculty(self, request, course_code=None):
        course = self.get_object()
        serializer = CourseFacultySerializer(data=request.data)
        if serializer.is_valid():
            faculty = serializer.validated_data.get("faculty")
            academic_year = serializer.validated_data.get("academic_year")
            semester = serializer.validated_data.get("semester")

            if course.faculty_assignments.filter(
                faculty=faculty,
                academic_year=academic_year,
                semester=semester
            ).exists():
                return Response(
                    {"detail": "This faculty member is already assigned to this course for this term."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            serializer.save(course=course)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        tags=["courses"],
        summary="List all faculty assigned to this course",
        responses={200: CourseFacultySerializer(many=True)},
    )
    @action(detail=True, methods=["get"], url_path="faculty")
    def list_faculty(self, request, course_code=None):
        course = self.get_object()
        faculty = course.faculty_assignments.all()
        serializer = CourseFacultySerializer(faculty, many=True)
        return Response(serializer.data)
