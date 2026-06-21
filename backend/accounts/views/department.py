from rest_framework import viewsets, status


from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiResponse,
)
from drf_spectacular.types import OpenApiTypes

from accounts.permissions import IsAdminOrReadOnly
from ..models import Department
from ..serializers import DepartmentSerializer, DepartmentCourseSerializerV2
from rest_framework.decorators import action
from rest_framework.response import Response


@extend_schema_view(
    list=extend_schema(
        summary="List all departments",
        description="Returns all departments ordered by name. **Access:** Any authenticated user.",
        responses={200: DepartmentSerializer(many=True)},
        tags=["Departments V2"],
    ),
    retrieve=extend_schema(
        summary="Retrieve a department",
        description="Returns a single department by its unique ``code``. **Access:** Any authenticated user.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code (e.g. ``CS``).",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        responses={
            200: DepartmentSerializer(),
            404: OpenApiResponse(description="No department with the given code."),
        },
        tags=["Departments V2"],
    ),
    create=extend_schema(
        summary="Create a department",
        description="Creates a new department. **Access:** Admin only.",
        request=DepartmentSerializer,
        responses={
            201: DepartmentSerializer(),
            400: OpenApiResponse(
                description="Validation error – missing or duplicate fields."
            ),
            403: OpenApiResponse(description="Forbidden – admin role required."),
        },
        tags=["Departments V2"],
    ),
    update=extend_schema(
        summary="Replace a department",
        description="Full update of a department record. **Access:** Admin only.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code.",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        request=DepartmentSerializer,
        responses={
            200: DepartmentSerializer(),
            400: OpenApiResponse(description="Validation error."),
            403: OpenApiResponse(description="Forbidden – admin role required."),
            404: OpenApiResponse(description="No department with the given code."),
        },
        tags=["Departments V2"],
    ),
    partial_update=extend_schema(
        summary="Partially update a department",
        description="Updates one or more fields of a department. **Access:** Admin only.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code.",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        request=DepartmentSerializer,
        responses={
            200: DepartmentSerializer(),
            400: OpenApiResponse(description="Validation error."),
            403: OpenApiResponse(description="Forbidden – admin role required."),
            404: OpenApiResponse(description="No department with the given code."),
        },
        tags=["Departments V2"],
    ),
    destroy=extend_schema(
        summary="Delete a department",
        description="Permanently deletes a department. **Access:** Admin only.",
        parameters=[
            OpenApiParameter(
                name="code",
                location=OpenApiParameter.PATH,
                description="The unique department code.",
                required=True,
                type=OpenApiTypes.STR,
            )
        ],
        responses={
            204: OpenApiResponse(description="Department deleted successfully."),
            403: OpenApiResponse(description="Forbidden – admin role required."),
            404: OpenApiResponse(description="No department with the given code."),
        },
        tags=["Departments V2"],
    ),
    courses=extend_schema(
        tags=["Departments V2"],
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
    ),
)
class DepartmentViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for Department records. Base URL: ``/api/v1/departments/``

    **Permission:** Read (list/retrieve) → any authenticated user. Write (create/update/delete) → admin only.
    Lookup field is ``code`` (the department's primary key), not ``id``.
    """

    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "code"

    @action(detail=True, methods=["get"], url_path="courses")
    def courses(self, request, code=None):
        try:
            department = Department.objects.get(code__iexact=code.strip())
        except Department.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        courses = (
            department.courses.prefetch_related("prerequisites")
            .filter(is_active=True)
            .order_by("course_code")
        )
        serializer = DepartmentCourseSerializerV2(courses, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
