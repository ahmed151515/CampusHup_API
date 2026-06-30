from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import User, Department, StudentProfile
from courses.models import Curriculum


class AssignCurriculumTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dept = Department.objects.create(code="03", name="cs")
        self.admin_user = User.objects.create_user(
            email="admin1@example.com", password="password", role="admin", department=self.dept, college_id="ADMIN01"
        )
        self.student_user = User.objects.create_user(
            email="student1@example.com", password="password", role="student", department=self.dept, college_id="STUDENT01"
        )
        if not hasattr(self.student_user, "student_profile"):
            StudentProfile.objects.create(user=self.student_user, join_date_year=2023)
        self.student_profile = self.student_user.student_profile

        self.curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )

    def test_admin_assigns_curriculum_to_student_returns_200(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-student-assign-curriculum",
            kwargs={"college_id": self.student_user.college_id},
        )
        response = self.client.patch(url, {"curriculum": self.curriculum.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_assign_curriculum_sets_student_profile_curriculum_fk(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-student-assign-curriculum",
            kwargs={"college_id": self.student_user.college_id},
        )
        self.client.patch(url, {"curriculum": self.curriculum.id})
        self.student_profile.refresh_from_db()
        self.assertEqual(self.student_profile.curriculum, self.curriculum)

    def test_assign_nonexistent_curriculum_returns_404(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-student-assign-curriculum",
            kwargs={"college_id": self.student_user.college_id},
        )
        response = self.client.patch(url, {"curriculum": 9999})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_assign_curriculum_without_curriculum_field_returns_400(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-student-assign-curriculum",
            kwargs={"college_id": self.student_user.college_id},
        )
        response = self.client.patch(url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_admin_cannot_assign_curriculum_returns_403(self):
        self.client.force_authenticate(user=self.student_user)
        url = reverse(
            "v2:v2-student-assign-curriculum",
            kwargs={"college_id": self.student_user.college_id},
        )
        response = self.client.patch(url, {"curriculum": self.curriculum.id})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
