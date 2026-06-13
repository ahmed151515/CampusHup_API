from django.urls import reverse
from rest_framework import status
from .base import BasePermissionTestCase
from assignments.models import Submission

class OwnershipIsolationTests(BasePermissionTestCase):

    def setUp(self):
        super().setUp()
        # Student 1 makes a submission
        self.submission1 = Submission.objects.create(
            assignment=self.assignment1,
            student=self.student1,
            file="path/to/file.pdf"
        )

    def test_student_cannot_read_others_submission(self):
        # Student 2 tries to read Student 1's submission detail
        url = reverse("v1:submission-detail", args=["CS101", self.assignment1.pk, self.submission1.pk])
        response = self.student2_client.get(url)
        # Because the queryset filters by student=user, the object won't be found
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_faculty_cannot_read_unassigned_course_submissions(self):
        # Faculty 2 is not assigned to CS101, but tries to read its submissions
        url = reverse("v1:submission-list", args=["CS101", self.assignment1.pk])
        response = self.faculty2_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_cannot_fetch_others_attendance(self):
        # Student 2 tries to fetch 'me' attendance for CS101
        url = reverse("v1:attendance-me", args=["CS101"])
        response = self.student2_client.get(url)
        # The permission class IsEnroll might block Student 2 completely because they are not enrolled in CS101
        # Let's see what happens. If blocked, 403.
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])
