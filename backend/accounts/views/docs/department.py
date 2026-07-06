from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiResponse
from drf_spectacular.types import OpenApiTypes
from accounts.serializers import DepartmentSerializer, DepartmentCourseSerializer

department_view_schema = extend_schema_view(
    list=extend_schema(
        summary="List all departments",
        description="Returns all departments in the system ordered by name. Accessible by any authenticated user.",
        responses={
            200: DepartmentSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
        },
        tags=["Departments"],
    ),
    retrieve=extend_schema(
        summary="Retrieve a department",
        description="Returns a single department detail identified by its unique department code. Accessible by any authenticated user.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code (e.g. 'CS').",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        responses={
            200: DepartmentSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            404: OpenApiResponse(description="No department found with the given code."),
        },
        tags=["Departments"],
    ),
    create=extend_schema(
        summary="Create a department",
        description="Creates a new academic department. Requires administrator privileges.",
        request=DepartmentSerializer,
        responses={
            201: DepartmentSerializer,
            400: OpenApiResponse(description="Validation error (e.g. duplicate code or name)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
        },
        tags=["Departments"],
    ),
    update=extend_schema(
        summary="Fully replace a department",
        description="Fully replaces all details of an existing department. Requires administrator privileges.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code to update.",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        request=DepartmentSerializer,
        responses={
            200: DepartmentSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No department found with the given code."),
        },
        tags=["Departments"],
    ),
    partial_update=extend_schema(
        summary="Partially update a department",
        description="Updates one or more fields of a department record. Requires administrator privileges.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code to update.",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        request=DepartmentSerializer,
        responses={
            200: DepartmentSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No department found with the given code."),
        },
        tags=["Departments"],
    ),
    destroy=extend_schema(
        summary="Delete a department",
        description="Permanently deletes a department. Requires administrator privileges.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code to delete.",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        responses={
            204: OpenApiResponse(description="Department deleted successfully."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires administrator privileges."),
            404: OpenApiResponse(description="No department found with the given code."),
        },
        tags=["Departments"],
    ),
    # courses=extend_schema(
    #     tags=["Departments"],
    #     summary="List department courses",
    #     description="Returns all active academic courses belonging to the specified department. Accessible by any authenticated user.",
    #     parameters=[
    #         OpenApiParameter(
    #             name="code",
    #             location=OpenApiParameter.PATH,
    #             description="The unique department code (e.g. 'CS').",
    #             required=True,
    #             type=OpenApiTypes.STR,
    #         )
    #     ],
    #     responses={
    #         200: DepartmentCourseSerializer(many=True),
    #         401: OpenApiResponse(description="Authentication credentials were not provided."),
    #         404: OpenApiResponse(description="No department found with the given code."),
    #     },
    # ),
)
