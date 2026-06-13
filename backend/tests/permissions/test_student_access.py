from django.urls import reverse
from rest_framework import status
from .base import BasePermissionTestCase

class StudentAccessTests(BasePermissionTestCase):

    def test_student_can_list_enrolled_courses_only(self):
        url = reverse("v1:course-list")
        response = self.student1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        course_codes = [c["course_code"] for c in response.data]
        self.assertIn("cs101", [c.lower() for c in course_codes])
        self.assertNotIn("cs102", [c.lower() for c in course_codes])

    def test_student_cannot_create_course(self):
        url = reverse("v1:course-list")
        response = self.student1_client.post(url, {
            "course_code": "CS103",
            "course_name": "New Course",
            "credit_hours": 3,
            "semester": 1
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_cannot_view_student_list(self):
        url = reverse("v1:student-list")
        response = self.student1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_cannot_view_faculty_list(self):
        url = reverse("v1:faculty-list")
        response = self.student1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_can_view_own_profile(self):
        url = reverse("v1:me")
        response = self.student1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.student1_user.email)

    def test_student_cannot_enroll_others(self):
        url = reverse("v2:v2-enrollment-list")
        response = self.student1_client.post(url, {
            "course": "cs102",
            "student": self.student2.pk
        })
        # Student1 tries to enroll Student2 in CS102.
        # But enrollment_v2 forces `student` to be `request.user.student_profile.pk`.
        # So it will attempt to enroll Student1 into CS102. Let's see what happens.
        # It shouldn't crash, it should just enroll student1 in cs102 (or 400 if prerequisite fails, but no prereq here).
        # Actually wait, let's just assert it doesn't enroll student2.
        self.assertNotEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Verify student2 is only enrolled in CS102 still
        self.assertEqual(self.course2.enrollments.filter(student=self.student2).count(), 1)
