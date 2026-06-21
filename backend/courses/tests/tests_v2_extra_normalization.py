"""
Extra V2 Tests — Case Normalization & Insensitivity
===================================================

Tests that v2 endpoints gracefully handle uppercase, lowercase, and trailing
whitespace in course codes for URL paths, body payloads, and query parameters.
"""

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_student
from courses.models import Course, Enrollment


def make_course(admin, dept, code: str) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=3,
        department=dept,
        semester=1,
    )


class TestV2CaseNormalization(TestCase):
    """Confirm v2 allows case-insensitive URL paths and payloads."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        # Create course (should end up as lowercase "algo101" and "ai101" in DB)
        self.algo = make_course(self.admin, self.dept, "ALGO101")
        self.ai = make_course(self.admin, self.dept, "AI101")

    def test_v2_course_lookup_is_case_insensitive(self):
        """GET /api/v2/courses/{UPPERCASE}/ should work."""
        response = self.client.get(
            f"/api/v2/courses/ALGO101/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["course_code"], "algo101")

        response = self.client.get(
            f"/api/v2/courses/algo101/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["course_code"], "algo101")

    def test_v2_course_create_normalizes_casing(self):
        """POST /api/v2/courses/ with uppercase course_code normalizes and works."""
        response = self.client.post(
            "/api/v2/courses/",
            {
                "course_code": "  DS202  ",
                "course_name": "Data Structures V2",
                "credit_hours": 4,
                "semester": 2,
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["course_code"], "ds202")

        # Uniqueness check with different casing (should raise 400 validation error, not 500 IntegrityError)
        response_dup = self.client.post(
            "/api/v2/courses/",
            {
                "course_code": "DS202",
                "course_name": "Data Structures Duplicate",
                "credit_hours": 4,
                "semester": 2,
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response_dup.status_code, status.HTTP_400_BAD_REQUEST)

    def test_v2_prerequisite_actions_normalize_payload(self):
        """add-prerequisite and remove-prerequisite actions normalize prerequisite code payload."""
        # Add prerequisite using uppercase "ALGO101"
        response = self.client.post(
            f"/api/v2/courses/AI101/add-prerequisite/",
            {"prerequisite": "ALGO101"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("algo101", response.data["prerequisites"])

        # Check self-prerequisite rejection with case variation
        response_self = self.client.post(
            f"/api/v2/courses/AI101/add-prerequisite/",
            {"prerequisite": "ai101"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response_self.status_code, status.HTTP_400_BAD_REQUEST)

        # Remove prerequisite using uppercase "ALGO101"
        response_del = self.client.delete(
            f"/api/v2/courses/AI101/remove-prerequisite/",
            {"prerequisite": "ALGO101"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response_del.status_code, status.HTTP_200_OK)
        self.assertEqual(response_del.data["prerequisites"], [])

    def test_v2_enrollment_normalizes_payload(self):
        """Creating enrollment in V2 accepts uppercase course code and normalizes it."""
        student = make_student("202790001")
        # Complete prerequisite first
        Enrollment.objects.create(
            course=self.algo, student=student.student_profile,
            grade=90, status="completed",
        )

        # Enroll in AI101 using uppercase code
        response = self.client.post(
            "/api/v2/courses/enrollments/",
            {"course": "AI101", "student": student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["course"], "ai101")


class TestEnrollmentSignalsGpa(TestCase):
    """Verify that Enrollment post_save and post_delete signals update GPA correctly."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202795001")
        self.algo = make_course(self.admin, self.dept, "ALGO_SIG")
        self.ai = make_course(self.admin, self.dept, "AI_SIG")

    def test_gpa_updates_on_status_change_and_deletion(self):
        # 1. Initially GPA is 0.00
        profile = self.student.student_profile
        self.assertEqual(profile.gpa, 0.00)

        # 2. Add completed enrollment -> GPA becomes 4.00
        enroll_algo = Enrollment.objects.create(
            course=self.algo,
            student=profile,
            grade=95,
            status="completed",
        )
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 4.00)

        # 3. Add second completed enrollment -> GPA recalculates
        enroll_ai = Enrollment.objects.create(
            course=self.ai,
            student=profile,
            grade=80,
            status="completed",
        )
        profile.refresh_from_db()
        # (4.0*3 + 3.0*3)/6 = 3.50
        self.assertEqual(profile.gpa, 3.50)

        # 4. Change status of AI enrollment to "dropped" -> GPA goes back to 4.00
        enroll_ai.status = "dropped"
        enroll_ai.save()
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 4.00)

        # 5. Delete ALGO enrollment -> GPA goes to 0.00
        enroll_algo.delete()
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 0.00)
