from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import User, Department
from courses.models import Curriculum, CurriculumLevel, CourseSlot, Course


class CurriculumAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dept = Department.objects.create(code="03", name="cs")
        self.admin_user = User.objects.create_user(
            email="admin1@example.com", password="password", role="admin", department=self.dept, college_id="ADMIN01"
        )
        self.student_user = User.objects.create_user(
            email="student1@example.com", password="password", role="student", department=self.dept, college_id="STUDENT01"
        )
        self.course1 = Course.objects.create(
            course_code="CS101",
            course_name="Intro to CS",
            credit_hours=3,
            is_active=True,
            created_by=self.admin_user,
        )

    def test_admin_can_create_curriculum_returns_201(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("v2:v2-curriculum-list")
        data = {
            "name": "Software Engineering 2026",
            "department": self.dept.pk,
            "catalog_year": 2026,
            "graduation_min_credits": 144,
            "max_credits_per_semester": 18,
            "max_credits_per_summer": 6,
        }
        response = self.client.post(url, data)
        if response.status_code != status.HTTP_201_CREATED:
            print("CREATE CURRICULUM ERROR:", response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Curriculum.objects.count(), 1)

    def test_non_admin_cannot_create_curriculum_returns_403(self):
        self.client.force_authenticate(user=self.student_user)
        url = reverse("v2:v2-curriculum-list")
        response = self.client.post(url, {})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_curricula_returns_200(self):
        Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("v2:v2-curriculum-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_retrieve_curriculum_returns_200(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("v2:v2-curriculum-detail", kwargs={"pk": curriculum.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "SE")

    def test_admin_can_patch_curriculum_returns_200(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("v2:v2-curriculum-detail", kwargs={"pk": curriculum.pk})
        response = self.client.patch(url, {"name": "SE 2025"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        curriculum.refresh_from_db()
        self.assertEqual(curriculum.name, "SE 2025")

    def test_admin_can_create_level_for_curriculum_returns_201(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("v2:v2-level-list", kwargs={"curriculum_pk": curriculum.pk})
        response = self.client.post(url, {"level_number": 1, "min_credits": 0, "curriculum": curriculum.pk})
        if response.status_code != status.HTTP_201_CREATED:
            print("CREATE LEVEL ERROR:", response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CurriculumLevel.objects.count(), 1)

    def test_admin_can_list_levels_for_curriculum_returns_200(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("v2:v2-level-list", kwargs={"curriculum_pk": curriculum.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_patch_level_returns_200(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-level-detail",
            kwargs={"curriculum_pk": curriculum.pk, "pk": level.pk},
        )
        response = self.client.patch(url, {"min_credits": 30})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        level.refresh_from_db()
        self.assertEqual(level.min_credits, 30)

    def test_admin_can_create_slot_for_level_returns_201(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-slot-list",
            kwargs={"curriculum_pk": curriculum.pk, "level_pk": level.pk},
        )
        data = {"type": "REQUIRED", "semester": "1", "course": self.course1.pk, "curriculum_level": level.pk}
        response = self.client.post(url, data)
        if response.status_code != status.HTTP_201_CREATED:
            print("CREATE SLOT ERROR:", response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CourseSlot.objects.count(), 1)

    def test_admin_can_add_eligible_course_to_slot_returns_200(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
        slot = CourseSlot.objects.create(curriculum_level=level, type="ELECTIVE", semester="1")
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-slot-add-eligible-course",
            kwargs={"curriculum_pk": curriculum.pk, "level_pk": level.pk, "pk": slot.pk},
        )
        response = self.client.post(url, {"course_code": self.course1.course_code})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(self.course1, slot.eligible_courses.all())

    def test_admin_can_remove_eligible_course_from_slot_returns_204(self):
        curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
        slot = CourseSlot.objects.create(curriculum_level=level, type="ELECTIVE", semester="1")
        slot.eligible_courses.add(self.course1)
        self.client.force_authenticate(user=self.admin_user)
        url = reverse(
            "v2:v2-slot-remove-eligible-course",
            kwargs={"curriculum_pk": curriculum.pk, "level_pk": level.pk, "pk": slot.pk, "course_code": self.course1.course_code},
        )
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertNotIn(self.course1, slot.eligible_courses.all())
