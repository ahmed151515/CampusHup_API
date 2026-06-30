from decimal import Decimal
from rest_framework import serializers
from django.db import transaction
from quiz.models import Quiz, Question, QuizSubmission, SubmissionAnswer

# --- QUESTIONS ---
class QuestionSerializerV2(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "question_type", "text", "order", "marks", "choice_1", "choice_2", "choice_3", "choice_4"]

class QuestionWriteSerializerV2(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = [
            "id",
            "question_type",
            "text",
            "order",
            "marks",
            "choice_1",
            "choice_2",
            "choice_3",
            "choice_4",
            "correct_choice",
        ]
        extra_kwargs = {
            "choice_1": {"required": False, "allow_blank": True},
            "choice_2": {"required": False, "allow_blank": True},
            "choice_3": {"required": False, "allow_blank": True},
            "choice_4": {"required": False, "allow_blank": True},
            "correct_choice": {"required": False, "allow_null": True},
        }

# --- QUIZ ---
class QuizListSerializerV2(serializers.ModelSerializer):
    question_count = serializers.IntegerField(source="questions.count", read_only=True)
    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "duration_minutes", "question_count"]

class QuizDetailSerializerV2(serializers.ModelSerializer):
    questions = QuestionSerializerV2(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "duration_minutes", "questions"]

class QuizFacultyDetailSerializerV2(serializers.ModelSerializer):
    questions = QuestionWriteSerializerV2(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "duration_minutes", "questions"]

class QuizCreateUpdateSerializerV2(serializers.ModelSerializer):
    questions = QuestionWriteSerializerV2(many=True)
    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "duration_minutes", "questions"]
        read_only_fields = ["id"]

    def validate_questions(self, value):
        orders = [q.get("order") for q in value if q.get("order") is not None]
        if len(orders) != len(set(orders)):
            raise serializers.ValidationError("Questions must have unique order values.")
        return value

    def create(self, validated_data):
        questions_data = validated_data.pop("questions", [])
        with transaction.atomic():
            quiz = Quiz.objects.create(**validated_data)
            for q in questions_data:
                Question.objects.create(quiz=quiz, **q)
            return quiz

    def update(self, instance, validated_data):
        """
        Replaces the quiz and its questions.
        Note: If submissions exist, deleting old questions will raise a ProtectedError.
        The caller (e.g., the ViewSet) is responsible for blocking updates if submissions exist.
        """
        questions_data = validated_data.pop("questions", None)
        with transaction.atomic():
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()
            if questions_data is not None:
                instance.questions.all().delete()
                for q in questions_data:
                    Question.objects.create(quiz=instance, **q)
            return instance

# --- SUBMISSION ---
class SubmitAnswerSerializerV2(serializers.Serializer):
    question_id = serializers.IntegerField()
    selected_choice = serializers.IntegerField(min_value=1, max_value=4, required=False, allow_null=True)
    text_answer = serializers.CharField(required=False, allow_blank=True)

class QuizSubmitSerializerV2(serializers.Serializer):
    answers = SubmitAnswerSerializerV2(many=True)

class SubmissionAnswerSerializerV2(serializers.ModelSerializer):
    is_correct = serializers.BooleanField(read_only=True)
    class Meta:
        model = SubmissionAnswer
        fields = ["question_id", "selected_choice", "text_answer", "score", "feedback", "graded_at", "is_correct"]

class QuizSubmissionSerializerV2(serializers.ModelSerializer):
    student = serializers.StringRelatedField()
    class Meta:
        model = QuizSubmission
        fields = ["id", "student", "score", "started_at", "submitted_at"]

class SubmissionAnswerDetailSerializerV2(serializers.ModelSerializer):
    question = QuestionSerializerV2(read_only=True)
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

class QuizSubmissionDetailSerializerV2(serializers.ModelSerializer):
    answers = SubmissionAnswerDetailSerializerV2(many=True, read_only=True)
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


class MyGradeSerializerV2(serializers.ModelSerializer):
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
class GradeEssaySerializerV2(serializers.Serializer):
    submission_id = serializers.IntegerField()
    question_id = serializers.IntegerField()
    score = serializers.DecimalField(max_digits=5, decimal_places=2)
    feedback = serializers.CharField(required=False, allow_blank=True)
