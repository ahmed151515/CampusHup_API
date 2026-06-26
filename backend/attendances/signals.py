from django.db.models.signals import post_save
from django.dispatch import receiver

from attendances.models import Attendance, AttendanceSession
from courses.models import Enrollment


@receiver(post_save, sender=AttendanceSession)
def create_attendance_rows_for_session(
    sender,
    instance,
    created,
    **kwargs,
):
    if not created:
        return

    enrollments = instance.course.enrollments.select_related("student")

    Attendance.objects.bulk_create(
        [
            Attendance(
                session=instance,
                student=enrollment.student,
            )
            for enrollment in enrollments
        ],
        ignore_conflicts=True,
    )
