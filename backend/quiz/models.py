from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone


CHOICE_OPTIONS = [
    (1, "Choice 1"),
    (2, "Choice 2"),
    (3, "Choice 3"),
    (4, "Choice 4"),
]

QUESTION_TYPES = [
    ('mcq', 'Multiple Choice'),
    ('essay', 'Essay'),
]


class Quiz(models.Model):
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="quizzes",
        to_field="course_code",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Time limit in minutes — enforced server-side.",
    )
    created_by = models.ForeignKey(
        "accounts.FacultyProfile",
        on_delete=models.PROTECT,
        related_name="created_quizzes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Quizzes"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.course_id})"


class Question(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    question_type = models.CharField(
        max_length=10,
        choices=QUESTION_TYPES,
        default='mcq',
        help_text="Type of question (e.g., mcq or essay).",
    )
    text = models.TextField()
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display sequence — lower values appear first.",
    )
    marks = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Points awarded for a correct answer.",
    )
    choice_1 = models.CharField(max_length=500, blank=True)
    choice_2 = models.CharField(max_length=500, blank=True)
    choice_3 = models.CharField(max_length=500, blank=True)
    choice_4 = models.CharField(max_length=500, blank=True)
    correct_choice = models.PositiveIntegerField(
        choices=CHOICE_OPTIONS,
        null=True,
        blank=True,
        help_text="The number (1-4) of the correct choice.",
    )

    class Meta:
        unique_together = ("quiz", "order")
        ordering = ["order"]

    def __str__(self):
        return f"Q{self.order}: {self.text[:60]}"

    def clean(self):
        super().clean()
        if self.pk:
            old_instance = Question.objects.get(pk=self.pk)
            if old_instance.question_type != self.question_type:
                raise ValidationError(
                    "Cannot change question type after creation.",
                    code="invalid_question_type_mutation",
                )
        
        if self.question_type == 'mcq':
            if not all([self.choice_1, self.choice_2, self.choice_3, self.choice_4, self.correct_choice]):
                raise ValidationError(
                    "MCQ questions require all 4 choices and a correct choice.",
                    code="invalid_mcq_data"
                )
        elif self.question_type == 'essay':
            if any([self.choice_1, self.choice_2, self.choice_3, self.choice_4, self.correct_choice]):
                raise ValidationError(
                    "Essay questions must not have choices or a correct choice.",
                    code="invalid_essay_data"
                )


class QuizSubmission(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="submissions",
    )
    student = models.ForeignKey(
        "accounts.StudentProfile",
        on_delete=models.PROTECT,
        related_name="quiz_submissions",
    )
    score = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Total marks earned. Null until submitted.",
    )
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Set when the student retrieves the quiz.",
    )
    submitted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Set when the student submits answers.",
    )

    class Meta:
        unique_together = ("quiz", "student")

    def __str__(self):
        return f"{self.student_id} → {self.quiz.title}"

    # ------------------------------------------------------------------
    # Business logic
    # ------------------------------------------------------------------

    def start(self) -> None:
        """
        Record the start time for time-limit enforcement.

        Raises ValidationError if:
        - The quiz has no questions (empty quiz protection).
        - The student has already submitted (cannot restart).
        """
        if not self.quiz.questions.exists():
            raise ValidationError(
                "Cannot start a quiz that has no questions.",
                code="empty_quiz",
            )
        if self.submitted_at is not None:
            raise ValidationError(
                "This quiz has already been submitted.",
                code="already_submitted",
            )
        if self.started_at is None:
            self.started_at = timezone.now()
            self.save(update_fields=["started_at"])

    def check_time_limit(self) -> None:
        """
        Raise ValidationError if the student's time has expired.

        Uses started_at + quiz.duration_minutes. If started_at is not set
        (submit-without-start edge case) this check is skipped because
        submit() auto-sets started_at to now() before calling this.
        """
        if self.started_at is None:
            return
        elapsed = timezone.now() - self.started_at
        limit = timezone.timedelta(minutes=self.quiz.duration_minutes)
        if elapsed > limit:
            raise ValidationError(
                "Time limit exceeded. Your submission is rejected.",
                code="time_expired",
            )

    def calculate_score(self) -> Decimal:
        """
        Sum the marks of every correctly answered question and manually graded essays.
        Returns a Decimal so it is safe to store in DecimalField.
        """
        total = Decimal("0")
        for answer in self.answers.select_related("question"):
            if answer.question.question_type == 'mcq' and answer.is_correct:
                total += Decimal(answer.question.marks)
            elif answer.question.question_type == 'essay' and answer.score is not None:
                total += Decimal(answer.score)
        return total

    def submit(self, answers: list[dict]) -> None:
        """
        Full submission flow. All business logic lives here; the view only
        calls this method.

        `answers` is a list of dicts: [{question_id: int, selected_choice: int}, ...]

        Raises ValidationError for:
        - Already submitted (double-submit guard).
        - Time limit exceeded.

        Edge cases handled internally:
        - Submit without /start/ → auto-records started_at = now().
        - Partial answers (unanswered questions) → accepted.
        """
        # Edge case #1: submit without calling /start/ first
        if self.started_at is None:
            self.start()

        # Edge case #2: already submitted
        if self.submitted_at is not None:
            raise ValidationError(
                "You have already submitted this quiz.",
                code="already_submitted",
            )

        # Edge case #3: time expired
        self.check_time_limit()

        # Validate questions
        quiz_question_ids = set(self.quiz.questions.values_list('id', flat=True))
        for item in answers:
            if item["question_id"] not in quiz_question_ids:
                raise ValidationError(
                    f"Question ID {item['question_id']} does not belong to this quiz.",
                    code="invalid_question",
                )

        # Persist answers (skip duplicates via get_or_create)
        for item in answers:
            defaults = {}
            if "selected_choice" in item:
                defaults["selected_choice"] = item["selected_choice"]
            if "text_answer" in item:
                defaults["text_answer"] = item["text_answer"]
                
            SubmissionAnswer.objects.update_or_create(
                submission=self,
                question_id=item["question_id"],
                defaults=defaults,
            )

        # Grade and finalise
        self.score = self.calculate_score()
        self.submitted_at = timezone.now()
        self.save(update_fields=["score", "submitted_at"])


class SubmissionAnswer(models.Model):
    STATUS_PENDING = "pending"
    STATUS_GRADED = "graded"
    STATUS_FAILED = "failed"
    GRADING_STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_GRADED, "Graded"),
        (STATUS_FAILED, "Failed"),
    ]

    submission = models.ForeignKey(
        QuizSubmission,
        on_delete=models.CASCADE,
        related_name="answers",
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.PROTECT,
        related_name="answers",
    )
    selected_choice = models.PositiveIntegerField(choices=CHOICE_OPTIONS, null=True, blank=True)
    text_answer = models.TextField(blank=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)
    referenced_sources = models.JSONField(null=True, blank=True, help_text="AI graded referenced sources")
    
    # AI Grading Tracking
    grading_status = models.CharField(
        max_length=20,
        choices=GRADING_STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    grading_error = models.TextField(null=True, blank=True)
    
    graded_by = models.ForeignKey(
        "accounts.FacultyProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="graded_answers"
    )
    graded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("submission", "question")

    def __str__(self):
        if self.question.question_type == 'essay':
            status = "Graded" if self.score is not None else "Pending Grading"
            return f"Answer: Q{self.question.order} → Essay ({status})"
        return (
            f"Answer: Q{self.question.order} → choice {self.selected_choice}"
            f" ({'✓' if self.is_correct else '✗'})"
        )

    def clean(self):
        super().clean()
        if self.question.question_type == 'mcq':
            if self.selected_choice is None:
                raise ValidationError("MCQ answers must have a selected choice.")
        elif self.question.question_type == 'essay':
            if not self.text_answer:
                raise ValidationError("Essay answers must have text.")
            
        if self.score is not None:
            if self.score > self.question.marks:
                raise ValidationError(f"Score cannot exceed the maximum marks ({self.question.marks}) for this question.")
            if self.score < 0:
                raise ValidationError("Score cannot be negative.")

    @property
    def is_correct(self) -> bool:
        """True when the student's choice matches the question's correct answer (MCQ only)."""
        if self.question.question_type == 'mcq':
            return self.selected_choice == self.question.correct_choice
        return False
