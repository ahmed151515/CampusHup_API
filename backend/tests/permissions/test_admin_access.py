from django.urls import reverse
from rest_framework import status
from .base import BasePermissionTestCase

class AdminAccessTests(BasePermissionTestCase):

    def test_admin_can_list_all_courses(self):
        url = reverse("v1:course-list")
        response = self.admin_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Sees both CS101 and CS102

    def test_admin_can_create_course(self):
        url = reverse("v1:course-list")
        response = self.admin_client.post(url, {
            "course_code": "CS103",
            "course_name": "New Course",
            "credit_hours": 3,
            "semester": 1
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_can_view_student_list(self):
        url = reverse("v1:student-list")
        response = self.admin_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_can_view_faculty_list(self):
        url = reverse("v1:faculty-list")
        response = self.admin_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_can_assign_faculty_to_course(self):
        url = reverse("v1:course-assign-faculty", args=[self.course2.pk])
        response = self.admin_client.post(url, {
            "faculty": self.faculty1.pk,
            "role": "assistant"
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
