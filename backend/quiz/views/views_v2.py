from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError, NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from quiz.models import Quiz, QuizSubmission, SubmissionAnswer
from quiz.permissions import IsFacultyOrAdmin, IsFacultyOfCourse, IsEnroll, DenyAll
from quiz.views import QuizViewSet
from quiz.serializers.v2 import (
    QuizListSerializerV2,
    QuizDetailSerializerV2,
    QuizFacultyDetailSerializerV2,
    QuizCreateUpdateSerializerV2,
    QuizSubmitSerializerV2,
    QuizSubmissionSerializerV2,
    MyGradeSerializerV2,
    GradeEssaySerializerV2,
    QuizSubmissionDetailSerializerV2,
)
from .docs import submission_detail_schema



@extend_schema_view(
    list=extend_schema(tags=["Quiz V2"], summary="List quizzes for a course (v2)"),
    create=extend_schema(
        tags=["Quiz V2"], summary="Create a quiz with nested questions (v2)"
    ),
    retrieve=extend_schema(
        tags=["Quiz V2"],
        summary="Retrieve a quiz with its questions (starts timer for students) (v2)",
    ),
    update=extend_schema(
        tags=["Quiz V2"], summary="Replace a quiz (blocked if submissions exist) (v2)"
    ),
    partial_update=extend_schema(
        tags=["Quiz V2"],
        summary="Partially update a quiz (blocked if submissions exist) (v2)",
    ),
    destroy=extend_schema(
        tags=["quiz-v2"], summary="Delete a quiz (blocked if submissions exist) (v2)"
    ),
)
class QuizViewSetV2(QuizViewSet):
    """
    Quiz management for a course (v2).
    Adds support for essay questions and manual grading.
    """

    def get_serializer_class(self):
        if self.action == "list":
            return QuizListSerializerV2
        if self.action in ("create", "update", "partial_update"):
            return QuizCreateUpdateSerializerV2
        if self.action == "retrieve":
            if getattr(self.request.user, "role", "") in ("faculty", "admin"):
                return QuizFacultyDetailSerializerV2
        if self.action == "grade":
            return GradeEssaySerializerV2
        if self.action == "submission_detail":
            return QuizSubmissionDetailSerializerV2
        return QuizDetailSerializerV2

    def get_permissions(self):
        match self.action:
            case "list" | "retrieve":
                perms = [IsAuthenticated, IsFacultyOrAdmin | IsEnroll]
            case "create" | "update" | "partial_update" | "destroy" | "grade":
                perms = [IsAuthenticated, IsFacultyOfCourse]
            case "submit" | "my_grade":
                perms = [IsAuthenticated, IsEnroll]
            case "submissions" | "submission_detail":
                perms = [IsAuthenticated, IsFacultyOrAdmin]
            case _:
                perms = [DenyAll]
        return [p() for p in perms]

    @extend_schema(
        tags=["quiz-v2"],
        summary="Submit quiz answers (v2: supports essays)",
        request=QuizSubmitSerializerV2,
    )
    @action(methods=["POST"], detail=True)
    def submit(self, request, course_code, pk=None):
        quiz = self.get_object()
        serializer = QuizSubmitSerializerV2(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            submission = QuizSubmission.objects.get(
                quiz=quiz,
                student=request.user.student_profile,
            )
        except QuizSubmission.DoesNotExist:
            raise ValidationError(
                {"detail": "You must open the quiz before submitting."}
            )

        try:
            submission.submit(serializer.validated_data["answers"])
        except DjangoValidationError as exc:
            raise ValidationError({"detail": exc.message})

        return Response(
            {
                "score": submission.score,
                "submitted_at": submission.submitted_at,
            },
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["quiz-v2"], summary="List all student submissions (faculty/admin) (v2)"
    )
    @action(methods=["GET"], detail=True)
    def submissions(self, request, course_code, pk=None):
        quiz = self.get_object()
        qs = quiz.submissions.select_related("student").prefetch_related(
            "answers__question"
        )
        serializer = QuizSubmissionSerializerV2(qs, many=True)
        return Response(serializer.data)

    @extend_schema(tags=["quiz-v2"], summary="Get own grade (student) (v2)")
    @action(methods=["GET"], detail=True, url_path="my-grade")
    def my_grade(self, request, course_code, pk=None):
        quiz = self.get_object()
        try:
            submission = QuizSubmission.objects.prefetch_related(
                "answers__question"
            ).get(quiz=quiz, student=request.user.student_profile)
        except QuizSubmission.DoesNotExist:
            raise NotFound("You have not submitted this quiz yet.")

        if submission.submitted_at is None:
            raise NotFound("You have not submitted this quiz yet.")

        serializer = MyGradeSerializerV2(submission)
        return Response(serializer.data)

    @extend_schema(
        tags=["quiz-v2"],
        summary="Grade an essay answer manually",
        request=GradeEssaySerializerV2,
    )
    @action(methods=["POST"], detail=True)
    def grade(self, request, course_code, pk=None):
        quiz = self.get_object()
        serializer = GradeEssaySerializerV2(data=request.data)
        serializer.is_valid(raise_exception=True)

        submission_id = serializer.validated_data["submission_id"]
        question_id = serializer.validated_data["question_id"]
        score = serializer.validated_data["score"]
        feedback = serializer.validated_data.get("feedback", "")

        try:
            answer = SubmissionAnswer.objects.select_related(
                "submission", "question"
            ).get(
                submission_id=submission_id,
                submission__quiz=quiz,
                question_id=question_id,
            )
        except SubmissionAnswer.DoesNotExist:
            raise NotFound("Answer not found for the given submission and question.")

        if answer.question.question_type != "essay":
            raise ValidationError(
                {"detail": "Only essay questions can be manually graded."}
            )

        # Update answer
        answer.score = score
        answer.feedback = feedback
        answer.graded_by = request.user.faculty_profile
        answer.graded_at = timezone.now()

        # Validation checks
        try:
            answer.clean()
        except DjangoValidationError as exc:
            raise ValidationError({"detail": exc.message})

        answer.save(update_fields=["score", "feedback", "graded_by", "graded_at"])

        # Re-calculate the submission's total score since a new grade was applied
        submission = answer.submission
        submission.score = submission.calculate_score()
        submission.save(update_fields=["score"])

        return Response(
            {
                "message": "Answer graded successfully.",
                "submission_total_score": submission.score,
            },
            status=status.HTTP_200_OK,
        )

    @submission_detail_schema
    @action(methods=["GET"], detail=True, url_path=r"submissions/(?P<submission_id>\d+)")
    def submission_detail(self, request, course_code, pk=None, submission_id=None):
        quiz = self.get_object()
        try:
            submission = quiz.submissions.select_related("student").prefetch_related(
                "answers__question"
            ).get(id=submission_id)
        except QuizSubmission.DoesNotExist:
            raise NotFound("Submission not found for this quiz.")

        serializer = self.get_serializer(submission)
        return Response(serializer.data)

