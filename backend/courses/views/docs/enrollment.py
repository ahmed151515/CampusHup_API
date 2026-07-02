from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse
from courses.serializers import EnrollmentSerializer

enrollment_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Enrollments"],
        summary="List all enrollments",
        description="Returns a list of course enrollments. Students can only see their own enrollments, while administrators can see all enrollments. Accessible to students and administrators.",
        responses={
            200: EnrollmentSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
        }
    ),
    create=extend_schema(
        tags=["Enrollments"],
        summary="Enroll a student in a course",
        description="Creates a new course enrollment. Enforces prerequisite check. Students can self-enroll (their profile is auto-assigned); administrators can enroll any student by providing the student ID. Requires student or administrator privileges.",
        request=EnrollmentSerializer,
        responses={
            201: EnrollmentSerializer,
            400: OpenApiResponse(description="Validation error: missing prerequisite, duplicate enrollment, or invalid slot."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
        }
    ),
    retrieve=extend_schema(
        tags=["Enrollments"],
        summary="Retrieve an enrollment record",
        description="Returns the details of a single course enrollment record.",
        responses={
            200: EnrollmentSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="No enrollment record found with the given ID."),
        }
    ),
    update=extend_schema(
        tags=["Enrollments"],
        summary="Fully update an enrollment",
        description="Replaces all fields of an existing enrollment record. Requires administrator privileges.",
        request=EnrollmentSerializer,
        responses={
            200: EnrollmentSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No enrollment record found with the given ID."),
        }
    ),
    partial_update=extend_schema(
        tags=["Enrollments"],
        summary="Partially update an enrollment",
        description="Partially updates one or more fields of an enrollment record. Requires administrator privileges.",
        request=EnrollmentSerializer,
        responses={
            200: EnrollmentSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No enrollment record found with the given ID."),
        }
    ),
    destroy=extend_schema(
        tags=["Enrollments"],
        summary="Delete an enrollment",
        description="Permanently deletes an enrollment record (de-enrolls the student). Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Enrollment record successfully deleted."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No enrollment record found with the given ID."),
        }
    ),
)
