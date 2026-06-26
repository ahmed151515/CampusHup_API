from tests.permissions.base import BasePermissionTestCase
from attendances.models import AttendanceSession


class AttendancePermissionsTests(BasePermissionTestCase):
    
    def setUp(self):
        super().setUp()
        self.session = AttendanceSession.start_session(
            course=self.course1.course_code,
            user=self.faculty1
        )
        
        self.course_code = self.course1.course_code
        self.sessions_url = f"/api/v1/{self.course_code}/attendance/sessions/"
        self.details_url = f"/api/v1/{self.course_code}/attendance/sessions/{self.session.id}/"
        self.extend_url = f"/api/v1/{self.course_code}/attendance/sessions/{self.session.id}/extend/"
        self.mark_url = f"/api/v1/{self.course_code}/attendance/mark_attendance/"
        self.me_url = f"/api/v1/{self.course_code}/attendance/me/"
        self.summary_url = f"/api/v1/{self.course_code}/attendance/summary/"
        
        # Override faculty1 client with a faculty NOT teaching course1 to test isolation if needed?
        # The prompt says: faculty 201/200. Usually means course faculty. We'll use self.faculty1_client.
        self.anon_client = self.client

    # create_session POST
    def test_create_session_student_returns_403(self):
        response = self.student1_client.post(self.sessions_url)
        self.assertEqual(response.status_code, 403)

    def test_create_session_faculty_returns_201_or_200(self):
        response = self.faculty1_client.post(self.sessions_url)
        self.assertIn(response.status_code, [200, 201])

    def test_create_session_admin_returns_403(self):
        response = self.admin_client.post(self.sessions_url)
        self.assertEqual(response.status_code, 403)

    def test_create_session_anonymous_returns_401(self):
        response = self.anon_client.post(self.sessions_url)
        self.assertEqual(response.status_code, 401)

    # list_session GET
    def test_list_session_student_returns_403(self):
        response = self.student1_client.get(self.sessions_url)
        self.assertEqual(response.status_code, 403)

    def test_list_session_faculty_returns_200(self):
        response = self.faculty1_client.get(self.sessions_url)
        self.assertEqual(response.status_code, 200)

    def test_list_session_admin_returns_200(self):
        response = self.admin_client.get(self.sessions_url)
        self.assertEqual(response.status_code, 200)

    def test_list_session_anonymous_returns_401(self):
        response = self.anon_client.get(self.sessions_url)
        self.assertEqual(response.status_code, 401)

    # details_session GET
    def test_details_session_student_returns_403(self):
        response = self.student1_client.get(self.details_url)
        self.assertEqual(response.status_code, 403)

    def test_details_session_faculty_returns_200(self):
        response = self.faculty1_client.get(self.details_url)
        self.assertEqual(response.status_code, 200)

    def test_details_session_admin_returns_200(self):
        response = self.admin_client.get(self.details_url)
        self.assertEqual(response.status_code, 200)

    def test_details_session_anonymous_returns_401(self):
        response = self.anon_client.get(self.details_url)
        self.assertEqual(response.status_code, 401)

    # extend_session PATCH
    def test_extend_session_student_returns_403(self):
        response = self.student1_client.patch(self.extend_url)
        self.assertEqual(response.status_code, 403)

    def test_extend_session_faculty_returns_200(self):
        response = self.faculty1_client.patch(self.extend_url)
        self.assertEqual(response.status_code, 200)

    def test_extend_session_admin_returns_403(self):
        response = self.admin_client.patch(self.extend_url)
        self.assertEqual(response.status_code, 403)

    def test_extend_session_anonymous_returns_401(self):
        response = self.anon_client.patch(self.extend_url)
        self.assertEqual(response.status_code, 401)

    # mark_attendance POST
    def test_mark_attendance_student_returns_200_or_4xx(self):
        response = self.student1_client.post(self.mark_url)
        self.assertEqual(response.status_code, 400)

    def test_mark_attendance_faculty_returns_403(self):
        response = self.faculty1_client.post(self.mark_url)
        self.assertEqual(response.status_code, 403)

    def test_mark_attendance_admin_returns_403(self):
        response = self.admin_client.post(self.mark_url)
        self.assertEqual(response.status_code, 403)

    def test_mark_attendance_anonymous_returns_401(self):
        response = self.anon_client.post(self.mark_url)
        self.assertEqual(response.status_code, 401)

    # me GET
    def test_me_student_returns_200(self):
        response = self.student1_client.get(self.me_url)
        self.assertEqual(response.status_code, 200)

    def test_me_faculty_returns_403(self):
        response = self.faculty1_client.get(self.me_url)
        self.assertEqual(response.status_code, 403)

    def test_me_admin_returns_403(self):
        response = self.admin_client.get(self.me_url)
        self.assertEqual(response.status_code, 403)

    def test_me_anonymous_returns_401(self):
        response = self.anon_client.get(self.me_url)
        self.assertEqual(response.status_code, 401)

    # summary GET
    def test_summary_student_returns_403(self):
        response = self.student1_client.get(self.summary_url)
        self.assertEqual(response.status_code, 403)

    def test_summary_faculty_returns_200(self):
        response = self.faculty1_client.get(self.summary_url)
        self.assertEqual(response.status_code, 200)

    def test_summary_admin_returns_200(self):
        response = self.admin_client.get(self.summary_url)
        self.assertEqual(response.status_code, 200)

    def test_summary_anonymous_returns_401(self):
        response = self.anon_client.get(self.summary_url)
        self.assertEqual(response.status_code, 401)
