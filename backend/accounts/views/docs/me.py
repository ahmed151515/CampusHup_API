from drf_spectacular.utils import extend_schema, PolymorphicProxySerializer, OpenApiResponse
from accounts.serializers import StudentSerializer, FacultySerializer, AdminSerializer, UserSerializer

me_schema = extend_schema(
    tags=["Me"],
    summary="Get current user's profile",
    description=(
        "Returns the profile of the currently authenticated user.\n\n"
        "The response shape depends on the caller's role:\n"
        "- **student** → StudentSerializer (includes student_profile)\n"
        "- **faculty** → FacultySerializer (includes faculty_profile)\n"
        "- **admin** → AdminSerializer (includes admin_profile)\n"
    ),
    request=None,
    responses={
        200: PolymorphicProxySerializer(
            component_name="UserProfile",
            serializers=[
                StudentSerializer,
                FacultySerializer,
                AdminSerializer,
                UserSerializer,
            ],
            resource_type_field_name=None,
        ),
        401: OpenApiResponse(
            description="Authentication credentials were not provided or are invalid."
        ),
    },
)
