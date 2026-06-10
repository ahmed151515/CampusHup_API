import datetime
from django.core.management.base import BaseCommand
from django.db import IntegrityError
from attendances.models import Attendance
from courses.models import Course
from accounts.models import StudentProfile


class Command(BaseCommand):
    help = "Seed attendance records for all enrolled students"

    def handle(self, *args, **options):
        courses = Course.objects.filter(is_active=True)
        if not courses.exists():
            self.stdout.write(self.style.WARNING("No active courses found."))
            return

        # Generate the last 10 weekdays (Mon-Sat, weekday 0-5)
        weekdays = []
        day = datetime.date.today()
        while len(weekdays) < 10:
            day -= datetime.timedelta(days=1)
            if day.weekday() < 6:  # Mon-Sat (0-5)
                weekdays.append(day)

        total = 0
        skipped = 0
        for course in courses:
            enrollments = course.enrollments.filter(status="active").select_related("student")
            for enrollment in enrollments:
                student = enrollment.student
                for i, date in enumerate(weekdays):
                    # Alternate present/absent to make data realistic (absent every 4th class)
                    is_present = (i % 4 != 3)
                    try:
                        # Use raw create to control the date; Attendance.date is auto_now
                        # so we insert directly and skip duplicates.
                        obj = Attendance(
                            student=student,
                            course=course,
                            is_present=is_present,
                        )
                        # Override the auto_now field before save
                        obj.date = date
                        Attendance.objects.filter(
                            student=student, course=course, date=date
                        ).delete()
                        obj.save()
                        total += 1
                    except IntegrityError:
                        skipped += 1
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f"  Attendance error: {e}"))

        self.stdout.write(self.style.SUCCESS(
            f"  Seeded {total} attendance records ({skipped} skipped) "
            f"across {courses.count()} course(s)."
        ))
