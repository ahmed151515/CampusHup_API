from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiResponse
from drf_spectacular.types import OpenApiTypes
from contents.serializers import MaterialSerializer

_COURSE_CODE_PARAM = OpenApiParameter(
    name="course_code",
    location=OpenApiParameter.PATH,
    description="The unique code of the course (e.g. CS301).",
    required=True,
    type=OpenApiTypes.STR,
)

_UPLOAD_REQUEST_SCHEMA = {
    "multipart/form-data": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "maxLength": 200},
            "file": {"type": "string", "format": "binary"},
        },
        "required": ["title", "file"],
    }
}

material_view_schema = extend_schema_view(
    list=extend_schema(
        summary="List course materials",
        description="Returns all PDF materials for the course. Enrolled students, course faculty, or administrators can access.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            200: MaterialSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden – not an admin, assigned faculty, or enrolled student."),
        },
        tags=["Contents"],
    ),
    retrieve=extend_schema(
        summary="Retrieve a single material",
        description="Returns a single PDF material record. Enrolled students, course faculty, or administrators can access.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            200: MaterialSerializer(),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden – not an admin, assigned faculty, or enrolled student."),
            404: OpenApiResponse(description="Material not found."),
        },
        tags=["Contents"],
    ),
    create=extend_schema(
        summary="Upload a PDF material",
        description=(
            "Upload a new PDF material for the course. Only PDF files are accepted. "
            "A thumbnail is generated automatically from the first page. "
            "Only course faculty or administrators can upload."
        ),
        parameters=[_COURSE_CODE_PARAM],
        request=_UPLOAD_REQUEST_SCHEMA,
        responses={
            201: MaterialSerializer(),
            400: OpenApiResponse(description="Validation error (non-PDF, oversized, corrupted, etc.)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden – not an admin or faculty of this course."),
        },
        tags=["Contents"],
    ),
    update=extend_schema(
        summary="Replace a material (full update)",
        description="Full replacement of the material record. File re-validation is applied. Only course faculty or administrators can replace.",
        parameters=[_COURSE_CODE_PARAM],
        request=_UPLOAD_REQUEST_SCHEMA,
        responses={
            200: MaterialSerializer(),
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden – not an admin or faculty of this course."),
            404: OpenApiResponse(description="Material not found."),
        },
        tags=["Contents"],
    ),
    partial_update=extend_schema(
        summary="Partially update a material",
        description="Update one or more fields. If a new file is provided it is re-validated. Only course faculty or administrators can update.",
        parameters=[_COURSE_CODE_PARAM],
        request=_UPLOAD_REQUEST_SCHEMA,
        responses={
            200: MaterialSerializer(),
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden – not an admin or faculty of this course."),
            404: OpenApiResponse(description="Material not found."),
        },
        tags=["Contents"],
    ),
    destroy=extend_schema(
        summary="Delete a material",
        description="Permanently deletes the material (and its stored file on S3). Blocked if AI indexing is actively processing the file. Only course faculty or administrators can delete.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            204: OpenApiResponse(description="Deleted successfully."),
            400: OpenApiResponse(description="Cannot delete material while AI indexing is in progress."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden – not an admin or faculty of this course."),
            404: OpenApiResponse(description="Material not found."),
        },
        tags=["Contents"],
    ),
)
