"""
courses/views/course_v2.py — Tasks 9 & 10
===========================================

Task 9: CourseViewSetV2 inherits v1 and swaps in CourseSerializerV2
        (adds 'prerequisites' field to every course response).

Task 10: Three prerequisite management @actions (admin-only write, read for all):
  POST   /api/v2/courses/{code}/add-prerequisite/
  DELETE /api/v2/courses/{code}/remove-prerequisite/
  GET    /api/v2/courses/{code}/prerequisites/

The v1 CourseViewSet (views/course.py) is never modified.

Plan reference: plan.md § Tasks 10-11
"""

from rest_framework import status, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiResponse, inline_serializer, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from accounts.permissions import IsAdmin
from accounts.models import Department
from courses.models import Course, Enrollment
from courses.serializers_v2 import CourseSerializerV2, DepartmentCourseSerializerV2
from courses.views.course import CourseViewSet


def get_eligible_courses(student_profile):
    """Evaluate academic planning eligibility rules to find eligible courses."""
    dept = student_profile.user.department
    department_courses = Course.objects.filter(
        department=dept,
        is_active=True
    ).prefetch_related("prerequisites").order_by("course_code")

    # Get all enrollments for this student
    enrollments = Enrollment.objects.filter(student=student_profile)
    
    # Map course_code to enrollment
    enrollment_map = {e.course_id: e for e in enrollments}

    eligible_courses = []
    for course in department_courses:
        course_code = course.course_code

        # Rule 1 & 2: Check student's enrollment status in this course
        enrollment = enrollment_map.get(course_code)
        if enrollment:
            if enrollment.status == "active":
                # Currently enrolled
                continue
            if enrollment.status == "completed":
                # Completed/passed successfully (grade is None or grade >= 50)
                if enrollment.grade is None or enrollment.grade >= 50:
                    continue

        # Rule 3: All prerequisites are satisfied
        prereqs = course.prerequisites.all()
        prereqs_satisfied = True
        for prereq in prereqs:
            prereq_enrollment = enrollment_map.get(prereq.course_code)
            if not prereq_enrollment:
                prereqs_satisfied = False
                break
            if prereq_enrollment.status != "completed":
                prereqs_satisfied = False
                break
            if prereq_enrollment.grade is not None and prereq_enrollment.grade < 50:
                prereqs_satisfied = False
                break
        
        if not prereqs_satisfied:
            continue

        eligible_courses.append(course)

    return eligible_courses

@extend_schema_view(
    list=extend_schema(
        tags=["Courses V2"],
        summary="List all courses (v2)",
        description="Returns list of active courses including their prerequisites list."
    ),
    create=extend_schema(
        tags=["Courses V2"],
        summary="Create a course (v2)",
        description="Creates a course with lowercase, stripped course code. Requires administrator privileges."
    ),
    retrieve=extend_schema(
        tags=["Courses V2"],
        summary="Retrieve a course (v2)",
        description="Retrieve a single course by its course code (case-insensitive in v2). Includes its prerequisites."
    ),
    update=extend_schema(
        tags=["Courses V2"],
        summary="Update a course (v2)",
        description="Fully updates a course. Requires administrator privileges."
    ),
    partial_update=extend_schema(
        tags=["Courses V2"],
        summary="Update a course partially (v2)",
        description="Partially updates one or more fields on a course. Requires administrator privileges."
    ),
    destroy=extend_schema(
        tags=["Courses V2"],
        summary="Delete a course (v2)",
        description="Deletes a course. Requires administrator privileges."
    ),
)
class CourseViewSetV2(CourseViewSet):
    """v2 — identical to v1 except:
    - Uses CourseSerializerV2 (adds 'prerequisites' field)
    - Exposes add-prerequisite / remove-prerequisite / prerequisites actions
    """

    serializer_class = CourseSerializerV2

    def get_object(self):
        """Override to support case-insensitive lookups on course_code (primary key)."""
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        if lookup_url_kwarg in self.kwargs:
            self.kwargs[lookup_url_kwarg] = self.kwargs[lookup_url_kwarg].strip().lower()
        return super().get_object()

    # ------------------------------------------------------------------
    # plan_test Task 10: POST /api/v2/courses/{code}/add-prerequisite/
    # ------------------------------------------------------------------

    @extend_schema(
        tags=["Courses V2"],
        summary="Add a prerequisite to a course",
        description="Allows an administrator to add a prerequisite course dependency to the target course.",
        request=inline_serializer(
            name="AddPrerequisiteRequest",
            fields={"prerequisite": serializers.CharField(help_text="Course code of the prerequisite course")},
        ),
        responses={
            200: CourseSerializerV2,
            400: OpenApiResponse(description="Invalid request payload or validation failure (e.g. self-prerequisite, duplicate)."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Target course not found."),
        },
    )
    @action(
        detail=True,
        methods=["post"],
        url_path="add-prerequisite",
        permission_classes=[IsAdmin],
    )
    def add_prerequisite(self, request, course_code=None):
        """Admin adds a prerequisite to this course.

        Payload: {"prerequisite": "<course_code>"}
        Returns: updated course representation (including prerequisites list).
        """
        course = self.get_object()
        prereq_code = request.data.get("prerequisite")

        if not prereq_code:
            return Response(
                {"prerequisite": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        prereq_code = prereq_code.strip().lower()

        # Reject self-prerequisite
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

    # ------------------------------------------------------------------
    # plan_test Task 10: DELETE /api/v2/courses/{code}/remove-prerequisite/
    # ------------------------------------------------------------------

    @extend_schema(
        tags=["Courses V2"],
        summary="Remove a prerequisite from a course",
        description="Allows an administrator to remove a prerequisite course dependency from the target course.",
        request=inline_serializer(
            name="RemovePrerequisiteRequest",
            fields={"prerequisite": serializers.CharField(help_text="Course code of the prerequisite to remove")},
        ),
        responses={
            200: CourseSerializerV2,
            400: OpenApiResponse(description="Invalid request payload or prerequisite not found on target course."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Target course not found."),
        },
    )
    @action(
        detail=True,
        methods=["delete"],
        url_path="remove-prerequisite",
        permission_classes=[IsAdmin],
    )
    def remove_prerequisite(self, request, course_code=None):
        """Admin removes a prerequisite from this course.

        Payload: {"prerequisite": "<course_code>"}
        Returns: updated course representation.
        """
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
                {"prerequisite": [f"'{prereq_code}' is not a prerequisite of this course."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        course.prerequisites.remove(prereq)
        serializer = self.get_serializer(course)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # ------------------------------------------------------------------
    # plan_test Task 10: GET /api/v2/courses/{code}/prerequisites/
    # ------------------------------------------------------------------

    @extend_schema(
        tags=["Courses V2"],
        summary="List prerequisites for a course",
        description="Returns a flat list of prerequisite course codes for the target course.",
        responses={
            200: OpenApiResponse(
                description="List of prerequisite codes.",
                response=inline_serializer(
                    name="PrerequisiteListResponse",
                    fields={"prerequisites": serializers.ListField(child=serializers.CharField(), help_text="List of course codes")},
                ),
            ),
            401: OpenApiResponse(description="Authentication required."),
            404: OpenApiResponse(description="Course not found."),
        },
    )
    @action(
        detail=True,
        methods=["get"],
        url_path="prerequisites",
        permission_classes=[IsAuthenticated],
    )
    def prerequisites(self, request, course_code=None):
        """Return the list of prerequisites for this course.

        Returns: {"prerequisites": ["code1", "code2", ...]}
        """
        course = self.get_object()
        codes = list(course.prerequisites.values_list("course_code", flat=True))
        return Response({"prerequisites": codes}, status=status.HTTP_200_OK)

    # ------------------------------------------------------------------
    # plan_test Step 3: GET /api/v2/courses/eligible-courses/
    # ------------------------------------------------------------------
    @extend_schema(
        tags=["Courses V2"],
        summary="Get eligible courses for current student",
        description="Returns a list of courses the authenticated student is eligible to enroll in.",
        responses={
            200: inline_serializer(
                name="EligibleCoursesResponse",
                fields={
                    "eligible_courses": inline_serializer(
                        name="EligibleCourse",
                        fields={"course_code": serializers.CharField()},
                        many=True
                    )
                }
            ),
            403: OpenApiResponse(description="Permission denied. Only students can access this endpoint."),
        }
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="eligible-courses",
        permission_classes=[IsAuthenticated],
    )
    def eligible_courses(self, request):
        user = request.user
        if user.role != "student" or not hasattr(user, "student_profile"):
            return Response(
                {"detail": "Only students can check their course eligibility."},
                status=status.HTTP_403_FORBIDDEN,
            )

        student_profile = user.student_profile
        eligible = get_eligible_courses(student_profile)
        
        data = {
            "eligible_courses": [
                {"course_code": course.course_code} for course in eligible
            ]
        }
        return Response(data, status=status.HTTP_200_OK)


@extend_schema_view(
    courses=extend_schema(
        tags=["Courses V2"],
        summary="List department courses",
        description="Returns all active courses belonging to a department by its unique code. Access: Any authenticated user.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code (e.g. CS).",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        responses={
            200: DepartmentCourseSerializerV2(many=True),
            404: OpenApiResponse(description="No department with the given code."),
        },
    )
)
class DepartmentViewSetV2(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    lookup_field = "code"
    queryset = Department.objects.all()

    @action(detail=True, methods=["get"], url_path="courses")
    def courses(self, request, code=None):
        try:
            department = Department.objects.get(code__iexact=code.strip())
        except Department.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        
        courses = Course.objects.filter(department=department, is_active=True).order_by("course_code")
        serializer = DepartmentCourseSerializerV2(courses, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


