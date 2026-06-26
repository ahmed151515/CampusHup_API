from rest_framework import status
from django.core.cache import cache
from .base import AttendanceAPITestCase
from attendances.models import Attendance, AttendanceSession
from accounts.models import User, StudentProfile


class AttendanceViewsTests(AttendanceAPITestCase):

    def setUp(self):
        super().setUp()
        self.attendance_url = f"/api/v1/{self.course.course_code}/attendance/mark_attendance/"
        self.me_url = f"/api/v1/{self.course.course_code}/attendance/me/"
        self.summary_url = f"/api/v1/{self.course.course_code}/attendance/summary/"

    def test_mark_attendance_valid(self):
        session = self.create_session()
        self.set_cache(session.code, session.id)
        
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.post(self.attendance_url, {"code": session.code})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        attendance = Attendance.objects.get(session=session, student=self.student1_profile)
        self.assertTrue(attendance.is_present)

    def test_mark_attendance_missing_code(self):
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.post(self.attendance_url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_mark_attendance_wrong_code(self):
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.post(self.attendance_url, {"code": "000000"})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_mark_attendance_expired_session_without_cache_returns_404(self):
        session = self.create_expired_session()
        cache.clear()
        
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.post(self.attendance_url, {"code": session.code})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_mark_attendance_already_marked(self):
        session = self.create_session()
        self.set_cache(session.code, session.id)
        Attendance.objects.filter(session=session, student=self.student1_profile).update(is_present=True)
        
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.post(self.attendance_url, {"code": session.code})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_mark_attendance_case_variants(self):
        session = self.create_session()
        self.set_cache(session.code, session.id)
        
        mixed_code = session.code[0].upper() + session.code[1:]
        cases = [session.code.upper(), mixed_code]
        for variant in cases:
            with self.subTest(variant=variant):
                Attendance.objects.filter(session=session, student=self.student1_profile).update(is_present=False)
                self.client.force_authenticate(user=self.student1_user)
                response = self.client.post(self.attendance_url, {"code": variant})
                self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_mark_attendance_unenrolled_student(self):
        session = self.create_session()
        self.set_cache(session.code, session.id)
        
        unenrolled_user = User.objects.create_user(
            email="unenrolled@example.com", password="pass", college_id="UNEN", role="student", department=self.department
        )
        unenrolled_profile = StudentProfile.objects.create(user=unenrolled_user, join_date_year=2024)
        
        self.client.force_authenticate(user=unenrolled_user)
        response = self.client.post(self.attendance_url, {"code": session.code})
        # The API returns 403 for unenrolled students
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_me_student_present(self):
        session = self.create_session()
        Attendance.objects.filter(session=session, student=self.student1_profile).update(is_present=True)
        
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.data["present_count"], 1)
        self.assertEqual(response.data["absent_count"], 0)
        self.assertEqual(response.data["total_sessions"], 1)

    def test_me_student_absent(self):
        self.create_session()
        
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.data["present_count"], 0)
        self.assertEqual(response.data["absent_count"], 1)

    def test_me_zero_sessions(self):
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.data["total_sessions"], 0)
        self.assertEqual(response.data["attendance_percentage"], 0)

    def test_me_percentage(self):
        session1 = self.create_session()
        session2 = self.create_session()
        session3 = self.create_session()
        
        Attendance.objects.filter(session=session1, student=self.student1_profile).update(is_present=True)
        
        self.client.force_authenticate(user=self.student1_user)
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.data["attendance_percentage"], 33.33)

    def test_me_isolation(self):
        session = self.create_session()
        
        Attendance.objects.filter(session=session, student=self.student1_profile).update(is_present=True)
        
        self.client.force_authenticate(user=self.student2_user)
        response = self.client.get(self.me_url)
        
        # Student2 is unaffected by student1
        self.assertEqual(response.data["present_count"], 0)

    def test_summary_total_sessions(self):
        self.create_session()
        self.create_session()
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.get(self.summary_url)
        
        self.assertEqual(response.data["total_sessions"], 2)
        self.assertEqual(len(response.data["students"]), 2)

    def test_summary_percentage(self):
        session1 = self.create_session()
        session2 = self.create_session()
        
        Attendance.objects.filter(session=session1, student=self.student1_profile).update(is_present=True)
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.get(self.summary_url)
        
        students = response.data["students"]
        s1_data = next(s for s in students if s["student_id"] == self.student1_profile.pk)
        
        self.assertEqual(s1_data["present_count"], 1)
        self.assertEqual(s1_data["absent_count"], 1)
        self.assertEqual(s1_data["attendance_percentage"], 50.0)

    def test_summary_zero_present(self):
        self.create_session()
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.get(self.summary_url)
        
        students = response.data["students"]
        s2_data = next(s for s in students if s["student_id"] == self.student2_profile.pk)
        
        self.assertEqual(s2_data["attendance_percentage"], 0.0)
