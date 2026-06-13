from django.urls import reverse
from rest_framework import status
from .base import BasePermissionTestCase

class FacultyAccessTests(BasePermissionTestCase):

    def test_faculty_can_list_assigned_courses_only(self):
        url = reverse("v1:course-list")
        response = self.faculty1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        course_codes = [c["course_code"] for c in response.data]
        self.assertIn("cs101", [c.lower() for c in course_codes])
        self.assertNotIn("cs102", [c.lower() for c in course_codes])

    def test_faculty_cannot_create_course(self):
        url = reverse("v1:course-list")
        response = self.faculty1_client.post(url, {
            "course_code": "CS103",
            "course_name": "New Course",
            "credit_hours": 3,
            "semester": 1
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_faculty_cannot_view_student_list(self):
        url = reverse("v1:student-list")
        response = self.faculty1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_faculty_cannot_view_faculty_list(self):
        url = reverse("v1:faculty-list")
        response = self.faculty1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_faculty_cannot_assign_faculty_to_course(self):
        url = reverse("v1:course-assign-faculty", args=["CS101"])
        response = self.faculty1_client.post(url, {
            "faculty": self.faculty2.pk,
            "role": "assistant"
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
