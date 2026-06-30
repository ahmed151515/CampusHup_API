from accounts.models import User, StudentProfile
from courses.models import Enrollment
from attendances.models import Attendance
from .base import AttendanceTestCase


class AttendanceSignalTests(AttendanceTestCase):

    def test_session_creation_creates_attendance_rows(self):
        session = self.create_session()
        
        # 2 students enrolled in setUp
        self.assertEqual(Attendance.objects.filter(session=session).count(), 2)

    def test_session_creation_marks_all_absent(self):
        session = self.create_session()
        
        attendances = Attendance.objects.filter(session=session)
        for attendance in attendances:
            self.assertFalse(attendance.is_present)

    def test_duplicate_signal_does_not_create_duplicates(self):
        session = self.create_session()
        
        # Manually trigger bulk_create with ignore_conflicts=True
        # to simulate signal firing twice
        enrollments = Enrollment.objects.filter(course_slot=self.course_slot).select_related('student')
        attendances_to_create = [
            Attendance(session=session, student=enrollment.student)
            for enrollment in enrollments
        ]
        Attendance.objects.bulk_create(attendances_to_create, ignore_conflicts=True)
        
        # Count should still be 2
        self.assertEqual(Attendance.objects.filter(session=session).count(), 2)

    def test_combined_signal_order_a(self):
        # student1 and student2 are already enrolled in setUp
        session1 = self.create_session()
        session2 = self.create_session()
        
        # Every combination of (student, session) has exactly one Attendance row
        students = [self.student1_profile, self.student2_profile]
        sessions = [session1, session2]
        
        for student in students:
            for session in sessions:
                self.assertEqual(
                    Attendance.objects.filter(student=student, session=session).count(), 1
                )

    def test_combined_signal_order_b(self):
        # session1 created before student3 enrolls
        session1 = self.create_session()
        
        # student3 enrolls
        student3_user = User.objects.create_user(
            email="student3@example.com", password="pass", college_id="STU3", role="student", department=self.department
        )
        student3_profile = StudentProfile.objects.create(user=student3_user, join_date_year=2024)
        Enrollment.objects.create(course_slot=self.course_slot, student=student3_profile, academic_year="2025/2026")
        
        # session2 created after student3 enrolls
        session2 = self.create_session()
        
        # Assert student1 has rows for session1 and session2
        self.assertEqual(Attendance.objects.filter(student=self.student1_profile, session=session1).count(), 1)
        self.assertEqual(Attendance.objects.filter(student=self.student1_profile, session=session2).count(), 1)
        
        # Assert student3 has NO rows for session1 (no backfill)
        self.assertEqual(Attendance.objects.filter(student=student3_profile, session=session1).count(), 0)
        
        # Assert student3 has a row for session2
        self.assertEqual(Attendance.objects.filter(student=student3_profile, session=session2).count(), 1)
