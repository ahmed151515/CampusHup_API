from rest_framework import status
from django.core.cache import cache
import datetime
from django.utils import timezone
from .base import AttendanceAPITestCase
from attendances.models import AttendanceSession


class SessionViewsTests(AttendanceAPITestCase):
    
    def setUp(self):
        super().setUp()
        self.sessions_url = f"/api/v1/{self.course.course_code}/attendance/sessions/"

    def test_create_session_faculty(self):
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.post(self.sessions_url)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("code", response.data)
        self.assertEqual(len(response.data["code"]), 6)
        
        # Verify cache
        code = response.data["code"]
        session_id = response.data["id"]
        self.assertEqual(cache.get(f"attendances_session_{code}"), session_id)
        
        # Verify student counts
        self.assertEqual(response.data["total_students"], 2)
        self.assertEqual(response.data["present_count"], 0)

    def test_create_session_active_exists(self):
        self.client.force_authenticate(user=self.faculty_user)
        # Create active session
        self.create_session()
        self.assertEqual(AttendanceSession.objects.count(), 1)
        
        # Second call
        response = self.client.post(self.sessions_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(AttendanceSession.objects.count(), 1)



    def test_list_sessions(self):
        # Create expired and active session
        session1 = self.create_expired_session()  # Older
        session2 = self.create_session()          # Newer
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.get(self.sessions_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data if isinstance(response.data, list) else response.data.get('results', response.data)
        self.assertEqual(len(results), 2)
        
        # Check ordering (descending by start_at)
        self.assertEqual(results[0]["id"], session2.id)
        self.assertEqual(results[1]["id"], session1.id)
        
        # Check attributes and is_active
        for item in results:
            self.assertIn("total_students", item)
            self.assertIn("present_count", item)
            self.assertIn("absent_count", item)
            if item["id"] == session2.id:
                self.assertTrue(item["is_active"])
            elif item["id"] == session1.id:
                self.assertFalse(item["is_active"])

    def test_details_session(self):
        session = self.create_session()
        detail_url = f"{self.sessions_url}{session.id}/"
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.get(detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("attendances", response.data)
        self.assertEqual(len(response.data["attendances"]), 2) # Enrolled students count
        
        # Check present_count
        self.assertEqual(response.data["present_count"], 0)
        self.assertEqual(response.data["absent_count"], 2)

    def test_details_session_not_found(self):
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.get(f"{self.sessions_url}9999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_extend_session(self):
        session = self.create_session()
        old_end_at = session.end_at
        extend_url = f"{self.sessions_url}{session.id}/extend/"
        
        self.set_cache(session.code, session.id)
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.patch(extend_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        session.refresh_from_db()
        self.assertGreater(session.end_at, old_end_at)
        
        # Cache should still hold same value
        self.assertEqual(cache.get(f"attendances_session_{session.code}"), session.id)

    def test_extend_session_not_found(self):
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.patch(f"{self.sessions_url}9999/extend/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_extend_session_already_expired(self):
        # Extending an expired session succeeds by design - there is no guard preventing it
        session = self.create_expired_session()
        extend_url = f"{self.sessions_url}{session.id}/extend/"
        
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.patch(extend_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_bulk_mark_present_student_forbidden(self):
        from attendances.models import Attendance

        session = self.create_session()
        bulk_url = f"{self.sessions_url}{session.id}/bulk-present/"

        self.client.force_authenticate(user=self.student1_user)
        response = self.client.patch(bulk_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(
            Attendance.objects.filter(session=session, is_present=True).exists()
        )

    def test_bulk_mark_present_faculty_succeeds(self):
        from attendances.models import Attendance

        session = self.create_session()
        bulk_url = f"{self.sessions_url}{session.id}/bulk-present/"

        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.patch(bulk_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Attendance.objects.filter(session=session, is_present=True).count(), 2
        )

    def test_bulk_mark_present_other_course_session_returns_404(self):
        from courses.models import Course, CourseFaculty

        other_course = Course.objects.create(
            course_code="CS999", course_name="Other Course", credit_hours=3
        )
        CourseFaculty.objects.create(
            course=other_course,
            faculty=self.faculty_profile,
            academic_year="2025/2026",
            semester="1",
        )
        other_session = AttendanceSession.start_session(
            course=other_course.course_code,
            user=self.faculty_profile,
        )
        bulk_url = f"{self.sessions_url}{other_session.id}/bulk-present/"

        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.patch(bulk_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
