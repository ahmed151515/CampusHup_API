from __future__ import annotations
from decimal import Decimal
from django.contrib.auth.models import AbstractUser
from django.db import models
from .managers import UserManager


# ---------------------------------------------------------------------------
# GPA conversion table (Task 1)
# ---------------------------------------------------------------------------

GRADE_TO_GPA_SCALE = [
    (95, 100, 4.0),
    (90, 94, 3.7),
    (85, 89, 3.3),
    (80, 84, 3.0),
    (75, 79, 2.7),
    (70, 74, 2.3),
    (65, 69, 2.0),
    (60, 64, 1.7),
    (55, 59, 1.3),
    (50, 54, 1.0),
    (0, 49, 0.0),
]


def grade_to_gpa_points(score: int) -> float:
    """Convert a numeric grade (0–100) to GPA points using GRADE_TO_GPA_SCALE.

    Raises ValueError if *score* is outside the valid 0–100 range.
    """
    if not (0 <= score <= 100):
        raise ValueError(f"Score {score} is outside the valid range 0\u2013100.")
    for min_score, max_score, points in GRADE_TO_GPA_SCALE:
        if min_score <= score <= max_score:
            return points


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True, primary_key=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    ROLE_CHOICES = [
        ("student", "Student"),
        ("faculty", "Faculty"),
        ("admin", "Admin"),
    ]

    username = None  # removed — using college_id instead

    college_id = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="College ID",
        help_text="Student: 202603001 | Faculty: DR001 | Admin: ADMIN01",
        primary_key=True,
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="student",
    )
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name="users"
    )

    objects = UserManager()

    USERNAME_FIELD = "college_id"
    REQUIRED_FIELDS = []

    @property
    def profile(self) -> StudentProfile | FacultyProfile | AdminProfile:
        if self.role == "student":
            return self.student_profile
        elif self.role == "faculty":
            return self.faculty_profile
        elif self.role == "admin":
            return self.admin_profile
        raise AttributeError(
            f"User '{self.college_id}' has role '{self.role}' \u2014 no profile"
        )

    def __str__(self):
        return f"{self.college_id} ({self.role})"


class StudentProfile(models.Model):
    """Extra data that only a student has."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
        limit_choices_to={"role": "student"},
        primary_key=True,
    )

    join_date_year = models.PositiveSmallIntegerField(
        help_text="The calendar year the student enrolled, e.g. 2023",
    )
    gpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        help_text="GPA on a 4.0 scale",
        default=0.00,
    )

    def __str__(self):
        return f"StudentProfile({self.user.college_id})"

    def refresh_gpa(self) -> None:
        """Recalculate this student's weighted GPA from completed enrollments.

        Only enrollments with status='completed' AND a non-null numeric grade
        are included.  Saves only the `gpa` field to avoid overwriting other
        concurrent updates.

        Task 3 — plan.md § Task 3.  Additive only; no v1 code calls this yet.
        """
        from courses.models import Enrollment  # local import to avoid circular

        completed = Enrollment.objects.filter(
            student=self,
            status="completed",
            grade__isnull=False,
        ).select_related("course")

        total_points = 0.0
        total_credits = 0

        for enrollment in completed:
            points = grade_to_gpa_points(enrollment.grade)
            credits = enrollment.course.credit_hours
            total_points += points * credits
            total_credits += credits

        if total_credits == 0:
            self.gpa = Decimal("0.00")
        else:
            self.gpa = Decimal(str(round(total_points / total_credits, 2)))

        self.save(update_fields=["gpa"])


class FacultyProfile(models.Model):
    """Extra data that only a faculty member has."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="faculty_profile",
        limit_choices_to={"role": "faculty"},
        primary_key=True,
    )

    def __str__(self):
        return f"FacultyProfile({self.user.college_id})"


class AdminProfile(models.Model):
    """Extra data that only an admin member has."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="admin_profile",
        limit_choices_to={"role": "admin"},
        primary_key=True,
    )

    def __str__(self):
        return f"AdminProfile({self.user.college_id})"


class Student(User):
    class Meta:
        proxy = True
        verbose_name = "Student"
        verbose_name_plural = "Students"

    def save(self, *args, **kwargs):
        self.role = "student"
        self.set_password(self.college_id)
        super().save(*args, **kwargs)


class Faculty(User):
    class Meta:
        proxy = True
        verbose_name = "Faculty"
        verbose_name_plural = "Faculty"

    def save(self, *args, **kwargs):
        self.role = "faculty"
        self.set_password(self.college_id)
        super().save(*args, **kwargs)


class Admin(User):
    class Meta:
        proxy = True
        verbose_name = "Admin"
        verbose_name_plural = "Admins"

    def save(self, *args, **kwargs):
        self.role = "admin"
        self.set_password(self.college_id)
        self.is_staff = True
        self.department_id = "05"
        super().save(*args, **kwargs)
