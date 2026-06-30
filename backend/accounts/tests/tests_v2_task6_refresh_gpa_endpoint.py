"""
Task 6 — v2 StudentViewSet with refresh-gpa Action
====================================================

Tests for the v2 endpoint:
    POST /api/v2/students/{college_id}/refresh-gpa/

Plan reference: plan.md § Task 6
Test plan reference: plan_test.md § Task 5 — v2 Refresh GPA Endpoint
  (test_v2_refresh_gpa_success, test_v2_refresh_gpa_unknown_student,
   test_v2_refresh_gpa_non_admin, test_v1_refresh_gpa_endpoint_not_found)
"""

from decimal import Decimal

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_student, make_faculty
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def make_course(admin, dept, code: str, credit_hours: int = 3) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
    )


def refresh_gpa_url(college_id: str) -> str:
    return f"/api/v2/accounts/students/{college_id}/refresh-gpa/"


# ---------------------------------------------------------------------------
# plan_test: test_v2_refresh_gpa_success
# ---------------------------------------------------------------------------


class TestV2RefreshGpaSuccess(TestCase):
    """plan_test: test_v2_refresh_gpa_success
    POST /api/v2/students/{id}/refresh-gpa/ as admin → 200 with {"gpa": "3.43"}
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202706001")
        self.client = APIClient()

        # Create two completed enrollments so GPA = 3.43
        course_a = make_course(self.admin, self.dept, "CS_T6_A", credit_hours=3)
        course_b = make_course(self.admin, self.dept, "CS_T6_B", credit_hours=4)

        self.curriculum = Curriculum.objects.create(
            department=self.dept,
            name="Test Curriculum",
            catalog_year=2025,
            graduation_min_credits=120,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.level = CurriculumLevel.objects.create(
            curriculum=self.curriculum,
            level_number=1,
            min_credits=0,
        )
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()

        slot_a = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=course_a,
            semester="1",
        )
        slot_b = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=course_b,
            semester="1",
        )

        Enrollment.objects.create(
            course_slot=slot_a,
            student=self.student.student_profile,
            grade=95,   # 4.0 × 3cr
            status="completed",
            academic_year="2025/2026",
        )
        Enrollment.objects.create(
            course_slot=slot_b,
            student=self.student.student_profile,
            grade=80,   # 3.0 × 4cr
            status="completed",
            academic_year="2025/2026",
        )

    def test_v2_refresh_gpa_returns_200(self):
        """plan_test: test_v2_refresh_gpa_success"""
        response = self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_v2_refresh_gpa_response_contains_gpa_key(self):
        response = self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(self.admin),
        )
        self.assertIn("gpa", response.data)

    def test_v2_refresh_gpa_response_gpa_is_string(self):
        """plan says: returns {"gpa": "3.43"} — must be a string, not float."""
        response = self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(self.admin),
        )
        self.assertIsInstance(response.data["gpa"], str)

    def test_v2_refresh_gpa_response_gpa_value_correct(self):
        """plan_test: test_v2_refresh_gpa_success — value is 3.43"""
        response = self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(self.admin),
        )
        self.assertEqual(Decimal(response.data["gpa"]), Decimal("3.43"))

    def test_v2_refresh_gpa_persists_to_db(self):
        """The action must persist the GPA, not just return it."""
        from accounts.models import StudentProfile
        self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(self.admin),
        )
        fresh = StudentProfile.objects.get(pk=self.student.student_profile.pk)
        self.assertEqual(fresh.gpa, Decimal("3.43"))

    def test_v2_refresh_gpa_no_enrollments_returns_zero(self):
        """Student with no completed enrollments → {"gpa": "0.00"}"""
        student2 = make_student("202706002")
        response = self.client.post(
            refresh_gpa_url(student2.college_id),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(response.data["gpa"]), Decimal("0.00"))


# ---------------------------------------------------------------------------
# plan_test: test_v2_refresh_gpa_unknown_student
# ---------------------------------------------------------------------------


class TestV2RefreshGpaUnknownStudent(TestCase):
    """plan_test: test_v2_refresh_gpa_unknown_student → 404"""

    def setUp(self):
        self.admin = make_admin()
        self.client = APIClient()

    def test_v2_refresh_gpa_unknown_college_id_returns_404(self):
        """plan_test: test_v2_refresh_gpa_unknown_student"""
        response = self.client.post(
            refresh_gpa_url("NOTEXIST999"),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------------------------
# plan_test: test_v2_refresh_gpa_non_admin
# ---------------------------------------------------------------------------


class TestV2RefreshGpaNonAdmin(TestCase):
    """plan_test: test_v2_refresh_gpa_non_admin → 403"""

    def setUp(self):
        make_department()
        self.admin = make_admin()
        self.student = make_student("202706003")
        self.faculty = make_faculty("DR706")
        self.client = APIClient()

    def test_v2_refresh_gpa_as_student_returns_403(self):
        """plan_test: test_v2_refresh_gpa_non_admin — student caller"""
        student2 = make_student("202706004")
        response = self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(student2),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_v2_refresh_gpa_as_faculty_returns_403(self):
        """plan_test: test_v2_refresh_gpa_non_admin — faculty caller"""
        response = self.client.post(
            refresh_gpa_url(self.student.college_id),
            **auth_header(self.faculty),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_v2_refresh_gpa_unauthenticated_returns_401(self):
        response = self.client.post(refresh_gpa_url(self.student.college_id))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# ---------------------------------------------------------------------------
# plan_test: test_v1_refresh_gpa_endpoint_not_found
# ---------------------------------------------------------------------------


class TestV1RefreshGpaEndpointNotFound(TestCase):
    """plan_test: test_v1_refresh_gpa_endpoint_not_found
    POST /api/v1/accounts/students/{id}/refresh-gpa/ must return 404
    because the action does not exist on the v1 viewset.
    """

    def setUp(self):
        self.admin = make_admin()
        self.student = make_student("202706005")
        self.client = APIClient()

    def test_v1_refresh_gpa_returns_404(self):
        """plan_test: test_v1_refresh_gpa_endpoint_not_found"""
        v1_url = f"/api/v1/accounts/students/{self.student.college_id}/refresh-gpa/"
        response = self.client.post(v1_url, **auth_header(self.admin))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------------------------
# v1 student endpoints remain fully accessible and unchanged
# ---------------------------------------------------------------------------


class TestV1StudentEndpointsUnchangedAfterTask6(TestCase):
    """Regression guard: v2 StudentViewSet inherits v1 but must not alter v1."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202706006")
        self.client = APIClient()

    def test_v1_student_list_still_works(self):
        response = self.client.get(
            "/api/v1/accounts/students/", **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_v1_student_detail_still_works(self):
        response = self.client.get(
            f"/api/v1/accounts/students/{self.student.college_id}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_v1_student_response_has_no_extra_fields(self):
        """v1 response shape must not change just because v2 viewset exists."""
        response = self.client.get(
            f"/api/v1/accounts/students/{self.student.college_id}/",
            **auth_header(self.admin),
        )
        self.assertNotIn("refresh_gpa", response.data)

    def test_v2_student_list_also_works(self):
        """v2 inherits v1 list — it should also list students."""
        response = self.client.get(
            "/api/v2/accounts/students/", **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
