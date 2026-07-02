from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse, inline_serializer
from rest_framework import serializers
from quiz.serializers import (
    QuizListSerializer,
    QuizDetailSerializer,
    QuizFacultyDetailSerializer,
    QuizCreateUpdateSerializer,
    QuizSubmitSerializer,
    QuizSubmissionSerializer,
    MyGradeSerializer,
    GradeEssaySerializer,
    QuizSubmissionDetailSerializer,
)

quiz_view_schema = extend_schema_view(
    list=extend_schema(
        tags=["Quizzes"],
        summary="List quizzes for a course",
        description="Returns a list of all quizzes registered in the course. Accessible by students, faculty, or admins enrolled in the course.",
        responses={
            200: QuizListSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
        }
    ),
    create=extend_schema(
        tags=["Quizzes"],
        summary="Create a quiz with nested questions",
        description="Creates a new quiz along with its questions. Requires faculty teaching the course or administrator privileges.",
        request=QuizCreateUpdateSerializer,
        responses={
            201: QuizCreateUpdateSerializer,
            400: OpenApiResponse(description="Validation error."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
        }
    ),
    retrieve=extend_schema(
        tags=["Quizzes"],
        summary="Retrieve a quiz with its questions",
        description="Returns details of a quiz along with its questions (starting the submission timer for students). Accessible by enrolled students, faculty, and admins.",
        responses={
            200: QuizDetailSerializer,  # Default, overridden in get_serializer_class for faculty/admin
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Quiz not found."),
        }
    ),
    update=extend_schema(
        tags=["Quizzes"],
        summary="Replace a quiz",
        description="Replaces all fields on a quiz. Blocked if student submissions already exist. Requires teaching faculty or admin privileges.",
        request=QuizCreateUpdateSerializer,
        responses={
            200: QuizCreateUpdateSerializer,
            400: OpenApiResponse(description="Validation error or quiz already has submissions."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Quiz not found."),
        }
    ),
    partial_update=extend_schema(
        tags=["Quizzes"],
        summary="Partially update a quiz",
        description="Partially updates one or more fields on a quiz. Blocked if student submissions already exist. Requires teaching faculty or admin privileges.",
        request=QuizCreateUpdateSerializer,
        responses={
            200: QuizCreateUpdateSerializer,
            400: OpenApiResponse(description="Validation error or quiz already has submissions."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Quiz not found."),
        }
    ),
    destroy=extend_schema(
        tags=["Quizzes"],
        summary="Delete a quiz",
        description="Permanently deletes a quiz. Blocked if student submissions already exist. Requires teaching faculty or admin privileges.",
        responses={
            204: OpenApiResponse(description="Quiz deleted successfully."),
            400: OpenApiResponse(description="Quiz cannot be deleted because submissions exist."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Quiz not found."),
        }
    ),
    submit=extend_schema(
        tags=["Quizzes"],
        summary="Submit quiz answers",
        description="Submits the student's answers to the quiz and computes the score. Supports essay manual grading. Requires enrolled student privileges.",
        request=QuizSubmitSerializer,
        responses={
            200: inline_serializer(
                name="QuizSubmitResponse",
                fields={
                    "score": serializers.FloatField(help_text="Calculated score (if auto-gradable)"),
                    "submitted_at": serializers.DateTimeField(help_text="Timestamp of submission"),
                }
            ),
            400: OpenApiResponse(description="Quiz not opened yet, time expired, or double submission."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires student role."),
        }
    ),
    submissions=extend_schema(
        tags=["Quizzes"],
        summary="List all student submissions",
        description="Returns a list of all student submissions for this quiz. Requires faculty or administrator privileges.",
        responses={
            200: QuizSubmissionSerializer(many=True),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires faculty or admin role."),
            404: OpenApiResponse(description="Quiz not found."),
        }
    ),
    my_grade=extend_schema(
        tags=["Quizzes"],
        summary="Get own grade details",
        description="Returns the authenticated student's own submission detail and grading feedback. Requires enrolled student privileges.",
        responses={
            200: MyGradeSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires student role."),
            404: OpenApiResponse(description="Submission not found (not submitted yet)."),
        }
    ),
    grade=extend_schema(
        tags=["Quizzes"],
        summary="Grade an essay answer manually",
        description="Allows a faculty member or administrator to grade an essay question answer manually. Requires teaching faculty or admin privileges.",
        request=GradeEssaySerializer,
        responses={
            200: inline_serializer(
                name="GradeEssayResponse",
                fields={
                    "message": serializers.CharField(help_text="Success message"),
                    "submission_total_score": serializers.FloatField(help_text="New updated total score of the submission"),
                }
            ),
            400: OpenApiResponse(description="Validation error (e.g. score exceeds question maximum)."),
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Requires faculty or admin role."),
            404: OpenApiResponse(description="Submission or question answer not found."),
        }
    ),
    submission_detail=extend_schema(
        tags=["Quizzes"],
        summary="Get detailed student submission with questions and answers",
        description="Allows a faculty member or administrator to retrieve a specific student's quiz submission along with all the quiz questions and the student's corresponding answers. Requires faculty or admin role.",
        responses={
            200: QuizSubmissionDetailSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided."),
            403: OpenApiResponse(description="Permission denied. Only faculty or admin enrolled in the course can access."),
            404: OpenApiResponse(description="Submission or quiz not found."),
        },
    )
)
