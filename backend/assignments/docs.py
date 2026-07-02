from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiResponse
from drf_spectacular.types import OpenApiTypes
from assignments.serializers import (
    AssignmentSerializer,
    AssignmentWriteSerializer,
    GradeSubmissionSerializer,
    SubmissionSerializer,
)

_COURSE_CODE_PARAM = OpenApiParameter(
    name="course_code",
    location=OpenApiParameter.PATH,
    description="The unique code of the course (e.g. CS301).",
    required=True,
    type=OpenApiTypes.STR,
)

_ASSIGNMENT_UPLOAD_SCHEMA = {
    "multipart/form-data": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "maxLength": 200},
            "description": {"type": "string"},
            "due_date": {"type": "string", "format": "date-time"},
            "max_grade": {"type": "number"},
            "file": {"type": "string", "format": "binary"},
        },
        "required": ["title", "description", "due_date", "max_grade"],
    }
}

_SUBMISSION_UPLOAD_SCHEMA = {
    "multipart/form-data": {
        "type": "object",
        "properties": {
            "file": {"type": "string", "format": "binary"},
        },
        "required": ["file"],
    }
}

assignment_view_schema = extend_schema_view(
    list=extend_schema(
        summary="List course assignments",
        description="Returns all assignments for the course. Enrolled students or faculty assigned to this course can access.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            200: AssignmentSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden. Not enrolled/assigned to course."),
        },
        tags=["Assignments"],
    ),
    retrieve=extend_schema(
        summary="Retrieve an assignment",
        description="Returns a single assignment record. Enrolled students or faculty assigned to this course can access.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            200: AssignmentSerializer(),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden. Not enrolled/assigned to course."),
            404: OpenApiResponse(description="Assignment not found."),
        },
        tags=["Assignments"],
    ),
    create=extend_schema(
        summary="Create an assignment",
        description="Create a new assignment for this course. Only teaching faculty can create assignments.",
        parameters=[_COURSE_CODE_PARAM],
        request=_ASSIGNMENT_UPLOAD_SCHEMA,
        responses={
            201: AssignmentSerializer(),
            400: OpenApiResponse(description="Validation error (missing fields/invalid data)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden. Only faculty of this course can create."),
        },
        tags=["Assignments"],
    ),
    update=extend_schema(
        summary="Update an assignment (full)",
        description="Full replacement of the assignment. Only teaching faculty can update.",
        parameters=[_COURSE_CODE_PARAM],
        request=_ASSIGNMENT_UPLOAD_SCHEMA,
        responses={
            200: AssignmentSerializer(),
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden."),
            404: OpenApiResponse(description="Assignment not found."),
        },
        tags=["Assignments"],
    ),
    partial_update=extend_schema(
        summary="Partially update an assignment",
        description="Update one or more fields of the assignment. Only teaching faculty can update.",
        parameters=[_COURSE_CODE_PARAM],
        request=_ASSIGNMENT_UPLOAD_SCHEMA,
        responses={
            200: AssignmentSerializer(),
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden."),
            404: OpenApiResponse(description="Assignment not found."),
        },
        tags=["Assignments"],
    ),
    destroy=extend_schema(
        summary="Delete an assignment",
        description="Permanently deletes the assignment and all its submissions. Only teaching faculty can delete.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            204: OpenApiResponse(description="Deleted successfully."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden."),
            404: OpenApiResponse(description="Assignment not found."),
        },
        tags=["Assignments"],
    ),
)

submission_view_schema = extend_schema_view(
    list=extend_schema(
        summary="List submissions",
        description="List student submissions. Students see only their own submission. Faculty see all submissions for this assignment.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            200: SubmissionSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
        },
        tags=["Submissions"],
    ),
    retrieve=extend_schema(
        summary="Retrieve a submission",
        description="Returns details of a single submission.",
        parameters=[_COURSE_CODE_PARAM],
        responses={
            200: SubmissionSerializer(),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden."),
            404: OpenApiResponse(description="Submission not found."),
        },
        tags=["Submissions"],
    ),
    create=extend_schema(
        summary="Submit an assignment",
        description="Upload a file as a submission for this assignment. Submitting after the due date marks the submission as late. Each student may submit only once. Enrolled students only.",
        parameters=[_COURSE_CODE_PARAM],
        request=_SUBMISSION_UPLOAD_SCHEMA,
        responses={
            201: SubmissionSerializer(),
            400: OpenApiResponse(description="Validation error (already submitted, etc.)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden. Enrolled students only."),
        },
        tags=["Submissions"],
    ),
    grade=extend_schema(
        summary="Grade a submission",
        description="Set a grade and optional feedback for a submission. Grade must not exceed the assignment's max_grade. Only teaching faculty can grade.",
        parameters=[_COURSE_CODE_PARAM],
        request=GradeSubmissionSerializer,
        responses={
            200: SubmissionSerializer(),
            400: OpenApiResponse(description="Grade exceeds max_grade or other validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Forbidden."),
            404: OpenApiResponse(description="Submission not found."),
        },
        tags=["Submissions"],
        methods=["PATCH"],
    ),
)
