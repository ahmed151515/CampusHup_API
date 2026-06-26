from django.db import models
from uuid import uuid4
from django.utils import timezone
from datetime import timedelta


# Create your models here.
class AttendanceSession(models.Model):
    DEFAULT_DURATION = timedelta(minutes=10)
    created_by = models.ForeignKey(
        "accounts.FacultyProfile",
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
        to_field="course_code",
    )

    start_at = models.DateTimeField(auto_now_add=True)
    end_at = models.DateTimeField()

    code = models.CharField(max_length=6)

    @property
    def is_active(self):
        return self.end_at > timezone.now()

    @classmethod
    def start_session(cls, course, user):

        # Note: 6-character hex code has a low but non-zero risk of collision over many sessions.
        code = str(uuid4())[:6].lower()
        session = cls(
            course_id=course,
            code=code,
            created_by=user,
            end_at=timezone.now() + cls.DEFAULT_DURATION,
        )

        session.save()
        return session

    def extend_session(self):
        self.end_at = timezone.now() + self.DEFAULT_DURATION
        self.save(update_fields=["end_at"])


class Attendance(models.Model):
    student = models.ForeignKey(
        "accounts.StudentProfile",
        on_delete=models.PROTECT,
        related_name="attendance",
    )

    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.PROTECT,
        related_name="attendances",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    is_present = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "session",
                    "student",
                ],
                name="unique_student_session",
            )
        ]
