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

    def test_student_cannot_view_admin_endpoints(self):
        for endpoint in ["v1:student-list", "v1:faculty-list"]:
            with self.subTest(endpoint=endpoint):
                url = reverse(endpoint)
                response = self.student1_client.get(url)
                self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_can_view_own_profile(self):
        url = reverse("v1:me")
        response = self.student1_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.student1_user.email)

    def test_student_cannot_enroll_others(self):
        # Student1 must have curriculum assigned to enroll
        self.student1.curriculum = self.curriculum
        self.student1.save()

        url = reverse("v1:enrollment-list")
        response = self.student1_client.post(url, {
            "course_slot": self.slot2.pk,
            "student": self.student2.pk
        })
        # Student1 tries to enroll Student2 in CS102.
        # But enrollment forces `student` to be `request.user.student_profile.pk`.
        # So it will attempt to enroll Student1 into CS102.
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify student2 is only enrolled in CS102 still (original setup enrollment)
        from courses.models import Enrollment
        self.assertEqual(Enrollment.objects.filter(course_slot=self.slot2, student=self.student2).count(), 1)
        # Verify student1 got enrolled instead of student2
        self.assertTrue(Enrollment.objects.filter(course_slot=self.slot2, student=self.student1).exists())
