from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse
from courses.serializers import CourseFacultySerializer

course_faculty_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Course Faculty"],
        summary="List faculty assigned to course",
        description="Returns a list of all faculty members assigned to the course. Requires administrator privileges.",
        responses={
            200: CourseFacultySerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        }
    ),
    retrieve=extend_schema(
        tags=["Course Faculty"],
        summary="Retrieve a faculty assignment detail",
        description="Returns the details of a single faculty course assignment. Requires administrator privileges.",
        responses={
            200: CourseFacultySerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Assignment record not found."),
        }
    ),
    create=extend_schema(
        tags=["Course Faculty"],
        summary="Assign faculty to a course",
        description="Assigns a faculty member to teach a course for a specific term/semester. Deactivates any existing assignment for that term first. Requires administrator privileges.",
        request=CourseFacultySerializer,
        responses={
            201: CourseFacultySerializer,
            400: OpenApiResponse(description="Faculty member is already assigned to this course for this term, or other validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Course not found."),
        }
    ),
    update=extend_schema(
        tags=["Course Faculty"],
        summary="Fully update a faculty assignment",
        description="Replaces all fields of an existing faculty assignment record. Requires administrator privileges.",
        request=CourseFacultySerializer,
        responses={
            200: CourseFacultySerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Assignment record not found."),
        }
    ),
    partial_update=extend_schema(
        tags=["Course Faculty"],
        summary="Partially update a faculty assignment",
        description="Partially updates one or more fields on a faculty assignment record. Requires administrator privileges.",
        request=CourseFacultySerializer,
        responses={
            200: CourseFacultySerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Assignment record not found."),
        }
    ),
    destroy=extend_schema(
        tags=["Course Faculty"],
        summary="Delete a faculty assignment",
        description="Permanently deletes a faculty course assignment. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Assignment successfully deleted."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Assignment record not found."),
        }
    ),
    deactivate=extend_schema(
        tags=["Course Faculty"],
        summary="Deactivate a faculty assignment",
        description="Deactivates an active faculty assignment record for a course. Requires administrator privileges.",
        responses={
            200: CourseFacultySerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="Assignment record not found."),
        }
    )
)
