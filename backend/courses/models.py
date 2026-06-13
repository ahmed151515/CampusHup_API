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
    department = models.ForeignKey(
        "accounts.Department", on_delete=models.CASCADE, related_name="courses"
    )
    semester = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(14)]
    )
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
    ROLE_CHOICES = [
        ("lecturer", "Lecturer"),
        ("assistant", "Assistant"),
    ]
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="faculty_assignments"
    )
    faculty = models.ForeignKey(
        "accounts.FacultyProfile",
        on_delete=models.CASCADE,
        related_name="course_assignments",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("course", "faculty")
        verbose_name_plural = "Course faculty"

    def __str__(self):
        return f"{self.faculty} - {self.course} ({self.role})"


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
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="enrollments"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    grade = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")

    def clean(self):
        """Enforce prerequisite completion at the domain layer.

        v1 remains unaffected because its serializer/view path does not call
        full_clean() or clean() explicitly. v2 invokes this rule on create.
        """
        super().clean()

        if not self.student_id or not self.course_id:
            return

        unmet = []
        completed_prerequisite_ids = set(
            Enrollment.objects.filter(
                student=self.student,
                status="completed",
                course__in=self.course.prerequisites.all(),
            ).values_list("course_id", flat=True)
        )

        for prerequisite in self.course.prerequisites.all():
            if prerequisite.course_code not in completed_prerequisite_ids:
                unmet.append(prerequisite.course_code)

        if unmet:
            raise ValidationError(
                {
                    "course": [
                        f"Missing prerequisite: {course_code}" for course_code in unmet
                    ]
                }
            )

    def __str__(self):
        return f"{self.student} enrolled in {self.course}"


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
