from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse, inline_serializer
from rest_framework import serializers
from courses.serializers import CourseSerializer

course_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Courses"],
        summary="List all courses",
        description="Returns a list of all active courses including their prerequisites. Accessible to any authenticated user.",
        responses={
            200: CourseSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
        },
    ),
    create=extend_schema(
        tags=["Courses"],
        summary="Create a course",
        description="Creates a new course. The course code is saved in trimmed lowercase. Requires administrator privileges.",
        request=CourseSerializer,
        responses={
            201: CourseSerializer,
            400: OpenApiResponse(description="Validation error (e.g. duplicate course code)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        },
    ),
    retrieve=extend_schema(
        tags=["Courses"],
        summary="Retrieve a course",
        description="Retrieves a single course by its unique course code (case-insensitive). Includes its prerequisites.",
        responses={
            200: CourseSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            404: OpenApiResponse(description="No course found with the given course code."),
        },
    ),
    update=extend_schema(
        tags=["Courses"],
        summary="Fully update a course",
        description="Replaces all editable fields of an existing course. Requires administrator privileges.",
        request=CourseSerializer,
        responses={
            200: CourseSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No course found with the given course code."),
        },
    ),
    partial_update=extend_schema(
        tags=["Courses"],
        summary="Partially update a course",
        description="Updates one or more fields on a course record. Requires administrator privileges.",
        request=CourseSerializer,
        responses={
            200: CourseSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No course found with the given course code."),
        },
    ),
    destroy=extend_schema(
        tags=["Courses"],
        summary="Delete a course",
        description="Permanently deletes a course. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Course successfully deleted."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No course found with the given course code."),
        },
    ),
    add_prerequisite=extend_schema(
        tags=["Courses"],
        summary="Add a prerequisite to a course",
        description="Allows an administrator to add a prerequisite course dependency to the target course.",
        request=inline_serializer(
            name="AddPrerequisiteRequest",
            fields={
                "prerequisite": serializers.CharField(
                    help_text="Course code of the prerequisite course (e.g. 'cs101')"
                )
            },
        ),
        responses={
            200: CourseSerializer,
            400: OpenApiResponse(
                description="Invalid request payload or validation failure (e.g. self-prerequisite, duplicate)."
            ),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Target course not found."),
        },
    ),
    remove_prerequisite=extend_schema(
        tags=["Courses"],
        summary="Remove a prerequisite from a course",
        description="Allows an administrator to remove a prerequisite course dependency from the target course.",
        request=inline_serializer(
            name="RemovePrerequisiteRequest",
            fields={
                "prerequisite": serializers.CharField(
                    help_text="Course code of the prerequisite to remove"
                )
            },
        ),
        responses={
            200: CourseSerializer,
            400: OpenApiResponse(
                description="Invalid request payload or prerequisite not found on target course."
            ),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Target course not found."),
        },
    ),
    prerequisites=extend_schema(
        tags=["Courses"],
        summary="List prerequisites for a course",
        description="Returns a flat list of prerequisite course codes for the target course.",
        responses={
            200: inline_serializer(
                name="PrerequisiteListResponse",
                fields={
                    "prerequisites": serializers.ListField(
                        child=serializers.CharField(),
                        help_text="List of course codes",
                    )
                },
            ),
            401: OpenApiResponse(description="Authentication required."),
            404: OpenApiResponse(description="Course not found."),
        },
    ),
    eligible_courses=extend_schema(
        tags=["Courses"],
        summary="Get eligible courses for current student",
        description="Returns a structured response of required and elective slots the authenticated student is eligible to enroll in.",
        responses={
            200: inline_serializer(
                name="StudentEligibleCoursesResponse",
                fields={
                    "eligible_required": serializers.ListField(child=serializers.DictField()),
                    "eligible_elective": serializers.ListField(child=serializers.DictField()),
                }
            ),
            400: OpenApiResponse(description="Student has no assigned curriculum."),
            401: OpenApiResponse(description="Authentication required."),
            403: OpenApiResponse(description="Permission denied. Requires student role."),
        },
    )
)
