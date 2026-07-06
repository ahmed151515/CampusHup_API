import datetime
from django.core.management.base import BaseCommand
from django.db import IntegrityError
from django.utils import timezone
from uuid import uuid4
from attendances.models import Attendance, AttendanceSession
from courses.models import Course, Enrollment
from accounts.models import StudentProfile, FacultyProfile


class Command(BaseCommand):
    help = "Seed attendance sessions and records for all enrolled students"

    def handle(self, *args, **options):
        courses = Course.objects.filter(is_active=True)
        if not courses.exists():
            self.stdout.write(self.style.WARNING("No active courses found."))
            return

        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(self.style.ERROR("Faculty dr001 not found. Run seed --dev first."))
            return

        # Generate the last 10 weekdays (Mon-Sat, weekday 0-5)
        weekdays = []
        day = datetime.date.today()
        while len(weekdays) < 10:
            day -= datetime.timedelta(days=1)
            if day.weekday() < 6:  # Mon-Sat (0-5)
                weekdays.append(day)

        total_sessions = 0
        total_records = 0
        
        for course in courses:
            # Get students actively enrolled in the course slot
            enrollments = Enrollment.objects.filter(
                course_slot__course=course,
                status="active"
            ).select_related("student")
            
            if not enrollments.exists():
                self.stdout.write(self.style.WARNING(f"  No active students enrolled in {course.course_code} — skipping attendance."))
                continue

            for idx, date in enumerate(weekdays):
                # Formulate start and end times for this weekday
                start_at_time = timezone.make_aware(
                    datetime.datetime.combine(date, datetime.time(9, 0))
                )
                end_at_time = timezone.make_aware(
                    datetime.datetime.combine(date, datetime.time(11, 0))
                )
                code = str(uuid4())[:6].lower()

                # Get or create the AttendanceSession
                # Since we want to backdate, we use update_or_create but handle the auto_now_add start_at by updating
                session, created = AttendanceSession.objects.get_or_create(
                    course=course,
                    code=code,
                    defaults={
                        "created_by": faculty,
                        "end_at": end_at_time,
                    }
                )
                # Override the auto_now_add start_at field in database using update
                AttendanceSession.objects.filter(id=session.id).update(
                    start_at=start_at_time,
                    end_at=end_at_time
                )
                total_sessions += 1

                for student_idx, enrollment in enumerate(enrollments):
                    student = enrollment.student
                    # Alternate present/absent realistically (absent every 4th class)
                    is_present = ((idx + student_idx) % 4 != 3)

                    Attendance.objects.update_or_create(
                        student=student,
                        session=session,
                        defaults={
                            "is_present": is_present
                        }
                    )
                    total_records += 1

        self.stdout.write(self.style.SUCCESS(
            f"  Seeded {total_sessions} attendance sessions and {total_records} attendance records "
            f"across active course(s)."
        ))
