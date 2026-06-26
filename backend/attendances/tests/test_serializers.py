from .base import AttendanceTestCase
from attendances.serializers import (
    StudentAttendanceStatsSerializer,
    StudentCourseAttendanceSerializer,
    AttendanceSessionSerializer,
    FacultySessionDetailSerializer
)
from attendances.models import Attendance


class SerializerTests(AttendanceTestCase):

    def test_student_attendance_stats_serializer(self):
        cases = [
            ({"total_sessions": 3, "present_count": 2}, 1, 66.67),
            ({"total_sessions": 0, "present_count": 0}, 0, 0.0),
        ]
        for data, expected_absent, expected_pct in cases:
            with self.subTest(data=data):
                serializer = StudentAttendanceStatsSerializer(data)
                self.assertEqual(serializer.data["absent_count"], expected_absent)
                self.assertEqual(serializer.data["attendance_percentage"], expected_pct)

    def test_student_course_attendance_serializer(self):
        cases = [
            ({"student_name": "Test", "total_sessions": 4, "present_count": 1}, 3, 25.0),
            ({"student_name": "Test", "total_sessions": 0, "present_count": 0}, 0, 0.0),
        ]
        for data, expected_absent, expected_pct in cases:
            with self.subTest(data=data):
                serializer = StudentCourseAttendanceSerializer(data)
                self.assertEqual(serializer.data["absent_count"], expected_absent)
                self.assertEqual(serializer.data["attendance_percentage"], expected_pct)

    def test_attendance_session_serializer(self):
        session = self.create_session()
        # Manually attach annotated fields expected by serializer
        session.total_students = 5
        session.present_count = 2
        serializer_active = AttendanceSessionSerializer(session)
        self.assertEqual(serializer_active.data["absent_count"], 3)
        self.assertTrue(serializer_active.data["is_active"])
        
        session_expired = self.create_expired_session()
        session_expired.total_students = 5
        session_expired.present_count = 2
        serializer_inactive = AttendanceSessionSerializer(session_expired)
        self.assertFalse(serializer_inactive.data["is_active"])

    def test_faculty_session_detail_serializer(self):
        session = self.create_session()
        # The signal already created attendance rows, so we just update them
        Attendance.objects.filter(session=session, student=self.student1_profile).update(is_present=True)
        Attendance.objects.filter(session=session, student=self.student2_profile).update(is_present=False)
        
        # We need to manually add present_count and total_students since it's required by base class
        session.total_students = 2
        session.present_count = 1
        
        serializer = FacultySessionDetailSerializer(session)
        
        # Verify nested attendances
        attendances_data = serializer.data["attendances"]
        self.assertEqual(len(attendances_data), 2)
        
        # Verify attendance contents
        first_row = next(row for row in attendances_data if row["student"] == self.student1_profile.pk)
        self.assertEqual(first_row["student_name"], self.student1_user.get_full_name())
        self.assertTrue(first_row["is_present"])
