from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse
from accounts.serializers import FacultySerializer

faculty_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Faculty"],
        summary="List all faculty members",
        description="Returns a paginated list of all active faculty accounts in the system. Requires administrator privileges.",
        responses={
            200: FacultySerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        },
    ),
    retrieve=extend_schema(
        tags=["Faculty"],
        summary="Retrieve a faculty member profile",
        description="Returns the full profile and registration details of a single faculty member identified by their unique college ID. Requires administrator privileges.",
        responses={
            200: FacultySerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No faculty member found with the provided college ID."),
        },
    ),
    create=extend_schema(
        tags=["Faculty"],
        summary="Create a new faculty member",
        description="Creates a new faculty user account and associated faculty profile. Password is auto-generated. Requires administrator privileges.",
        request=FacultySerializer,
        responses={
            201: FacultySerializer,
            400: OpenApiResponse(description="Validation error on input fields (e.g. duplicate email, invalid department)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        },
    ),
    update=extend_schema(
        tags=["Faculty"],
        summary="Fully update a faculty member profile",
        description="Replaces all writable fields on a faculty member account and their faculty profile. Requires administrator privileges.",
        request=FacultySerializer,
        responses={
            200: FacultySerializer,
            400: OpenApiResponse(description="Validation error on input fields."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No faculty member found with the provided college ID."),
        },
    ),
    partial_update=extend_schema(
        tags=["Faculty"],
        summary="Partially update a faculty member profile",
        description="Partially updates one or more fields on a faculty member account and/or their faculty profile. Requires administrator privileges.",
        request=FacultySerializer,
        responses={
            200: FacultySerializer,
            400: OpenApiResponse(description="Validation error on input fields."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No faculty member found with the provided college ID."),
        },
    ),
    destroy=extend_schema(
        tags=["Faculty"],
        summary="Deactivate a faculty member account",
        description="Soft-deletes the faculty member account by setting is_active to False. Their data remains in the database. Requires administrator privileges.",
        responses={
            204: OpenApiResponse(description="Faculty member account successfully deactivated."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No faculty member found with the provided college ID."),
        },
    ),
)
