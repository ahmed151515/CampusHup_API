from decimal import Decimal
from rest_framework import serializers
from quiz.models import QuizSubmission, SubmissionAnswer
from .question import QuestionSerializer

class SubmitAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    selected_choice = serializers.IntegerField(min_value=1, max_value=4, required=False, allow_null=True)
    text_answer = serializers.CharField(required=False, allow_blank=True)

class QuizSubmitSerializer(serializers.Serializer):
    answers = SubmitAnswerSerializer(many=True)

class SubmissionAnswerSerializer(serializers.ModelSerializer):
    is_correct = serializers.BooleanField(read_only=True)
    class Meta:
        model = SubmissionAnswer
        fields = ["question_id", "selected_choice", "text_answer", "score", "feedback", "graded_at", "is_correct"]

class QuizSubmissionSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField()
    class Meta:
        model = QuizSubmission
        fields = ["id", "student", "score", "started_at", "submitted_at"]

class SubmissionAnswerDetailSerializer(serializers.ModelSerializer):
    question = QuestionSerializer(read_only=True)
    is_correct = serializers.BooleanField(read_only=True)
    class Meta:
        model = SubmissionAnswer
        fields = [
            "question_id",
            "question",
            "selected_choice",
            "text_answer",
            "score",
            "feedback",
            "graded_at",
            "is_correct",
        ]

class QuizSubmissionDetailSerializer(serializers.ModelSerializer):
    answers = SubmissionAnswerDetailSerializer(many=True, read_only=True)
    student = serializers.StringRelatedField()
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)
    class Meta:
        model = QuizSubmission
        fields = [
            "id",
            "quiz",
            "quiz_title",
            "student",
            "score",
            "started_at",
            "submitted_at",
            "answers",
        ]

class MyGradeSerializer(serializers.ModelSerializer):
    total_questions = serializers.SerializerMethodField()
    correct_count = serializers.SerializerMethodField()
    total_marks = serializers.SerializerMethodField()
    class Meta:
        model = QuizSubmission
        fields = ["score", "submitted_at", "total_questions", "correct_count", "total_marks"]

    def get_total_questions(self, obj) -> int:
        return obj.quiz.questions.count()

    def get_correct_count(self, obj) -> int:
        return sum(1 for a in obj.answers.select_related("question") if a.is_correct)

    def get_total_marks(self, obj) -> Decimal:
        return Decimal(sum(q.marks for q in obj.quiz.questions.all()))

# --- GRADING ---
class GradeEssaySerializer(serializers.Serializer):
    submission_id = serializers.IntegerField()
    question_id = serializers.IntegerField()
    score = serializers.DecimalField(max_digits=5, decimal_places=2)
    feedback = serializers.CharField(required=False, allow_blank=True)
