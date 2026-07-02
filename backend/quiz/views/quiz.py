from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError, NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from quiz.models import Quiz, QuizSubmission, SubmissionAnswer
from quiz.permissions import IsFacultyOrAdmin, IsFacultyOfCourse, IsEnroll, DenyAll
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
from .docs import quiz_view_schema

@quiz_view_schema
class QuizViewSet(viewsets.ModelViewSet):
    """
    Quiz management for a course.
    """

    def get_queryset(self):
        return (
            Quiz.objects.filter(course_id=self.kwargs["course_code"])
            .prefetch_related("questions")
            .select_related("created_by")
        )

    def get_serializer_class(self):
        if self.action == "list":
            return QuizListSerializer
        if self.action in ("create", "update", "partial_update"):
            return QuizCreateUpdateSerializer
        if self.action == "retrieve":
            if getattr(self.request.user, "role", "") in ("faculty", "admin"):
                return QuizFacultyDetailSerializer
        if self.action == "grade":
            return GradeEssaySerializer
        if self.action == "submission_detail":
            return QuizSubmissionDetailSerializer
        return QuizDetailSerializer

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

    def perform_create(self, serializer):
        serializer.save(
            course_id=self.kwargs["course_code"],
            created_by=self.request.user.faculty_profile,
        )

    def perform_update(self, serializer):
        if self.get_object().submissions.exists():
            raise ValidationError(
                {"detail": "Cannot edit a quiz that already has student submissions."}
            )
        serializer.save()

    def perform_destroy(self, instance):
        if instance.submissions.exists():
            raise ValidationError(
                {"detail": "Cannot delete a quiz that already has student submissions."}
            )
        instance.delete()

    def retrieve(self, request, *args, **kwargs):
        quiz = self.get_object()

        if getattr(request.user, "role", "") == "student":
            submission, _ = QuizSubmission.objects.get_or_create(
                quiz=quiz,
                student=request.user.student_profile,
            )
            try:
                submission.start()
            except DjangoValidationError as exc:
                raise ValidationError({"detail": exc.message})

        serializer = self.get_serializer(quiz)
        return Response(serializer.data)

    @action(methods=["POST"], detail=True)
    def submit(self, request, course_code, pk=None):
        quiz = self.get_object()
        serializer = QuizSubmitSerializer(data=request.data)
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

    @action(methods=["GET"], detail=True)
    def submissions(self, request, course_code, pk=None):
        quiz = self.get_object()
        qs = quiz.submissions.select_related("student").prefetch_related(
            "answers__question"
        )
        serializer = QuizSubmissionSerializer(qs, many=True)
        return Response(serializer.data)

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

        serializer = MyGradeSerializer(submission)
        return Response(serializer.data)

    @action(methods=["POST"], detail=True)
    def grade(self, request, course_code, pk=None):
        quiz = self.get_object()
        serializer = GradeEssaySerializer(data=request.data)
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

        answer.score = score
        answer.feedback = feedback
        answer.graded_by = request.user.faculty_profile
        answer.graded_at = timezone.now()

        try:
            answer.clean()
        except DjangoValidationError as exc:
            raise ValidationError({"detail": exc.message})

        answer.save(update_fields=["score", "feedback", "graded_by", "graded_at"])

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
