from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Course(models.Model):
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        limit_choices_to={"role": "admin"},
        related_name="created_courses",
    )
    course_code = models.CharField(max_length=20, primary_key=True)
    course_name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    credit_hours = models.PositiveIntegerField()

    is_active = models.BooleanField(default=True)
    prerequisites = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="required_by",
    )  # Task 7 — self-referential, non-symmetrical; v1 serializer does NOT expose this
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        """Reject self-prerequisites (A cannot require itself).

        Task 7 — called automatically by ModelForm and full_clean().
        The M2M is saved before clean() so we can inspect it.
        """
        if (
            not self._state.adding
            and self.pk
            and self.prerequisites.filter(pk=self.pk).exists()
        ):
            raise ValidationError("A course cannot be its own prerequisite.")

    def __str__(self):
        return f"{self.course_code} - {self.course_name}"

    def save(self, *args, **kwargs):
        """Task 7 — Normalize course_code to lowercase before every save.

        This applies to both v1 and v2 writes, ensuring the PK is always
        in a consistent format (e.g. 'CS101' → 'cs101').
        """
        self.course_code = self.course_code.strip().lower()
        super().save(*args, **kwargs)


class CourseFaculty(models.Model):
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="faculty_assignments"
    )
    faculty = models.ForeignKey(
        "accounts.FacultyProfile",
        on_delete=models.CASCADE,
        related_name="course_assignments",
    )
    academic_year = models.CharField(max_length=9)
    semester = models.CharField(
        max_length=10,
        choices=[("1", "Semester 1"), ("2", "Semester 2"), ("SUMMER", "Summer")],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("course", "faculty", "academic_year", "semester")
        verbose_name_plural = "Course faculty"

    def __str__(self):
        return f"{self.faculty} - {self.course} ({self.academic_year} {self.semester})"


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("dropped", "Dropped"),
        ("completed", "Completed"),
    ]
    student = models.ForeignKey(
        "accounts.StudentProfile",
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    course_slot = models.ForeignKey(
        "courses.CourseSlot", on_delete=models.CASCADE, related_name="enrollments"
    )
    academic_year = models.CharField(max_length=9)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    grade = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course_slot")

    def clean(self):
        super().clean()
        if not self.student_id or not self.course_slot_id:
            return
        # Local import is intentional: eligibility.py is created in Step 3,
        # after models in Step 1. The import is deferred so it never fails
        # at module load time, only at call time (when the service exists).
        from common.eligibility import validate_enrollment_prerequisites

        validate_enrollment_prerequisites(self.student, self.course_slot)

    def __str__(self):
        return f"{self.student} enrolled in {self.course_slot}"


class Timetable(models.Model):
    DAYS_OF_WEEK = [
        ("Mon", "Monday"),
        ("Tue", "Tuesday"),
        ("Wed", "Wednesday"),
        ("Thu", "Thursday"),
        ("Fri", "Friday"),
        ("Sat", "Saturday"),
    ]
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="timetables"
    )
    faculty = models.ForeignKey(
        "accounts.FacultyProfile", on_delete=models.CASCADE, related_name="timetables"
    )
    day_of_week = models.CharField(max_length=3, choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=50)
    semester = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.course} schedule on {self.day_of_week}"


class Curriculum(models.Model):
    department = models.ForeignKey(
        "accounts.Department", on_delete=models.CASCADE, related_name="curricula"
    )
    name = models.CharField(max_length=255)
    catalog_year = models.PositiveSmallIntegerField()
    graduation_min_credits = models.PositiveSmallIntegerField()
    max_credits_per_semester = models.PositiveSmallIntegerField()
    max_credits_per_summer = models.PositiveSmallIntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.catalog_year})"


class CurriculumLevel(models.Model):
    curriculum = models.ForeignKey(
        Curriculum, on_delete=models.CASCADE, related_name="levels"
    )
    level_number = models.PositiveSmallIntegerField()
    min_credits = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ("curriculum", "level_number")
        ordering = ["level_number"]

    def __str__(self):
        return f"Level {self.level_number} — {self.curriculum.name}"


class CourseSlot(models.Model):
    SLOT_TYPE_CHOICES = [("REQUIRED", "Required"), ("ELECTIVE", "Elective")]
    SEMESTER_CHOICES = [("1", "Semester 1"), ("2", "Semester 2"), ("SUMMER", "Summer")]

    curriculum_level = models.ForeignKey(
        CurriculumLevel, on_delete=models.CASCADE, related_name="slots"
    )
    type = models.CharField(max_length=10, choices=SLOT_TYPE_CHOICES)
    course = models.ForeignKey(
        "Course",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="required_slots",
    )
    eligible_courses = models.ManyToManyField(
        "Course", blank=True, related_name="elective_slots"
    )
    semester = models.CharField(max_length=10, choices=SEMESTER_CHOICES)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.type} slot — {self.curriculum_level}"
